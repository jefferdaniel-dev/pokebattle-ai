"""Acceso a la PokeAPI."""
from typing import Optional

import requests

from .models import Pokemon

BASE_URL = "https://pokeapi.co/api/v2/pokemon"
SPRITE_URL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{id}.png"
MAX_POKEMON_ID = 898
TIMEOUT = 10


class PokemonNotFound(Exception):
    """No existe un Pokémon con ese código o nombre."""


def parse_pokemon(data: dict) -> Pokemon:
    """Convierte la respuesta JSON de la PokeAPI en un Pokemon."""
    return Pokemon(
        id=data["id"],
        name=data["name"].capitalize(),
        types=[t["type"]["name"].capitalize() for t in data["types"]],
        stats={s["stat"]["name"]: s["base_stat"] for s in data["stats"]},
        efforts={s["stat"]["name"]: s["effort"] for s in data["stats"]},
    )


def get_pokemon(identifier) -> Pokemon:
    """Busca un Pokémon por número o nombre. Lanza PokemonNotFound si no existe."""
    ident = str(identifier).strip().lower()
    response = requests.get(f"{BASE_URL}/{ident}", timeout=TIMEOUT)
    if response.status_code == 404:
        raise PokemonNotFound(ident)
    response.raise_for_status()
    return parse_pokemon(response.json())


def get_sprite_bytes(pokemon_id: int) -> Optional[bytes]:
    """Descarga la imagen oficial del Pokémon. Devuelve None si falla."""
    try:
        response = requests.get(SPRITE_URL.format(id=pokemon_id), timeout=TIMEOUT)
        response.raise_for_status()
        return response.content
    except requests.RequestException:
        return None
