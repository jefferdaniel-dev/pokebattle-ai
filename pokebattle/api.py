"""Acceso a la PokeAPI."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Dict, List, Optional

import requests

from .models import DEFAULT_LEVEL, Evolution, Move, Pokemon, Species

BASE_URL = "https://pokeapi.co/api/v2/pokemon"
SPECIES_URL = "https://pokeapi.co/api/v2/pokemon-species"
MOVE_URL = "https://pokeapi.co/api/v2/move"
SPRITE_URL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{id}.png"
MAX_POKEMON_ID = 898
TIMEOUT = 10
# El nivel de cada ataque cambia según el juego: se usa el primero de esta lista
# en que aparezca el Pokémon. Entre los dos cubren hasta MAX_POKEMON_ID.
VERSION_GROUPS = ("sword-shield", "ultra-sun-ultra-moon")
REGIONAL_SUFFIXES = ("-alola", "-galar", "-hisui", "-paldea")


class PokemonNotFound(Exception):
    """No existe un Pokémon con ese código o nombre."""


def parse_learnset(moves: List[dict]) -> Dict[str, int]:
    """Ataques que se aprenden subiendo de nivel, con su nivel, en un solo juego."""
    for group in VERSION_GROUPS:
        learnset: Dict[str, int] = {}
        for entry in moves:
            for detail in entry["version_group_details"]:
                if detail["version_group"]["name"] == group and detail["move_learn_method"]["name"] == "level-up":
                    move_id, level = entry["move"]["name"], detail["level_learned_at"]
                    learnset[move_id] = min(level, learnset.get(move_id, level))
        if learnset:
            return learnset
    return {}


def parse_pokemon(data: dict, level: int = DEFAULT_LEVEL) -> Pokemon:
    """Convierte la respuesta JSON de la PokeAPI en un Pokemon."""
    return Pokemon(
        id=data["id"],
        name=data["name"].capitalize(),
        types=[t["type"]["name"].capitalize() for t in data["types"]],
        stats={s["stat"]["name"]: s["base_stat"] for s in data["stats"]},
        efforts={s["stat"]["name"]: s["effort"] for s in data["stats"]},
        learnset=parse_learnset(data.get("moves", [])),
        level=level,
        base_experience=data.get("base_experience") or 0,
    )


def parse_move(data: dict) -> Move:
    """Convierte la respuesta JSON de la PokeAPI en un Move."""
    names = {n["language"]["name"]: n["name"] for n in data["names"]}
    return Move(
        id=data["name"],
        name=names.get("es", data["name"].replace("-", " ").capitalize()),
        type=data["type"]["name"].capitalize(),
        category=data["damage_class"]["name"],
        power=data["power"],
        accuracy=data["accuracy"],
    )


def id_from_url(url: str) -> int:
    return int(url.rstrip("/").rsplit("/", 1)[-1])


def parse_evolutions(chain: dict, species_id: int) -> List[Evolution]:
    """Evoluciones directas por nivel de una especie, dentro de su cadena evolutiva.

    Las demás condiciones (hora, género, clima...) no existen en este juego y se
    ignoran. Se descartan las evoluciones de formas regionales.
    """
    if id_from_url(chain["species"]["url"]) != species_id:
        return [e for child in chain["evolves_to"] for e in parse_evolutions(child, species_id)]
    evolutions = []
    for child in chain["evolves_to"]:
        levels = [d["min_level"] for d in child["evolution_details"]
                  if d["trigger"]["name"] == "level-up" and d["min_level"] and not is_regional(d)]
        child_id = id_from_url(child["species"]["url"])
        if levels and child_id <= MAX_POKEMON_ID:
            evolutions.append(Evolution(child_id, min(levels)))
    return evolutions


def is_regional(detail: dict) -> bool:
    form = (detail.get("required_pokemon_form") or {}).get("name", "")
    return bool(detail.get("region")) or form.endswith(REGIONAL_SUFFIXES)


def get_json(url: str) -> dict:
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


@lru_cache(maxsize=None)
def get_species(species_id: int) -> Species:
    """Tabla de experiencia y evoluciones. Sirve para números hasta MAX_POKEMON_ID."""
    data = get_json(f"{SPECIES_URL}/{species_id}")
    levels = get_json(data["growth_rate"]["url"])["levels"]
    chain = get_json(data["evolution_chain"]["url"])["chain"]
    return Species(
        experience={entry["level"]: entry["experience"] for entry in levels},
        evolutions=parse_evolutions(chain, species_id),
    )


def get_pokemon(identifier, level: int = DEFAULT_LEVEL) -> Pokemon:
    """Busca un Pokémon por número o nombre. Lanza PokemonNotFound si no existe."""
    ident = str(identifier).strip().lower()
    if not ident:  # sin esto la PokeAPI respondería con la lista completa
        raise PokemonNotFound(ident)
    response = requests.get(f"{BASE_URL}/{ident}", timeout=TIMEOUT)
    if response.status_code == 404:
        raise PokemonNotFound(ident)
    response.raise_for_status()
    return parse_pokemon(response.json(), level)


@lru_cache(maxsize=None)
def get_move(move_id: str) -> Move:
    """Busca un ataque. Se guarda en memoria para no pedirlo dos veces."""
    return parse_move(get_json(f"{MOVE_URL}/{move_id}"))


def get_known_moves(pokemon: Pokemon) -> List[Move]:
    """Ataques que el Pokémon ya aprendió a su nivel. Los descarga en paralelo."""
    known = [move_id for move_id, learned_at in pokemon.learnset.items() if learned_at <= pokemon.level]
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(get_move, known))


def get_sprite_bytes(pokemon_id: int) -> Optional[bytes]:
    """Descarga la imagen oficial del Pokémon. Devuelve None si falla."""
    try:
        response = requests.get(SPRITE_URL.format(id=pokemon_id), timeout=TIMEOUT)
        response.raise_for_status()
        return response.content
    except requests.RequestException:
        return None
