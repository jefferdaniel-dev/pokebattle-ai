"""Acceso a la PokeAPI."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Dict, List, Optional

import requests

from .models import DEFAULT_LEVEL, Move, Pokemon

BASE_URL = "https://pokeapi.co/api/v2/pokemon"
MOVE_URL = "https://pokeapi.co/api/v2/move"
SPRITE_URL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{id}.png"
MAX_POKEMON_ID = 898
TIMEOUT = 10
# El nivel de cada ataque cambia según el juego: se usa el primero de esta lista
# en que aparezca el Pokémon. Entre los dos cubren hasta MAX_POKEMON_ID.
VERSION_GROUPS = ("sword-shield", "ultra-sun-ultra-moon")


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
    response = requests.get(f"{MOVE_URL}/{move_id}", timeout=TIMEOUT)
    response.raise_for_status()
    return parse_move(response.json())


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
