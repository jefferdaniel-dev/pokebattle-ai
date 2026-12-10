"""Guarda y lee la partida en un archivo JSON.

Solo se guarda lo que no se puede volver a pedir a la PokeAPI: las stats y los
tipos salen del número y el nivel del Pokémon.
"""
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from .api import MAX_POKEMON_ID
from .models import Pokemon
from .moves import MAX_MOVES
from .progress import MAX_LEVEL

PATH = Path(__file__).resolve().parents[1] / "saves" / "partida.json"
VERSION = 1


class SaveError(Exception):
    """El archivo de la partida existe, pero no se puede leer."""


@dataclass(frozen=True)
class SavedPokemon:
    id: int
    name: str
    level: int
    experience: int
    moves: List[str]


def exists() -> bool:
    return PATH.exists()


def save(pokemon: Pokemon) -> None:
    data = {
        "version": VERSION,
        "equipo": [{
            "id": pokemon.id,
            "nombre": pokemon.name,
            "nivel": pokemon.level,
            "experiencia": pokemon.experience,
            "ataques": [move.id for move in pokemon.moves],
        }],
    }
    PATH.parent.mkdir(parents=True, exist_ok=True)
    # Se escribe aparte y luego se reemplaza: si algo falla a mitad, queda la partida anterior
    temporary = PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, PATH)


def load() -> SavedPokemon:
    """Lee la partida. Lanza SaveError si el archivo está dañado o es de otra versión."""
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
        if data["version"] != VERSION:
            raise ValueError(f"versión {data['version']} desconocida")
        entry = data["equipo"][0]
        saved = SavedPokemon(int(entry["id"]), str(entry["nombre"]), int(entry["nivel"]),
                             int(entry["experiencia"]), [str(move_id) for move_id in entry["ataques"]])
        if not (1 <= saved.id <= MAX_POKEMON_ID and 1 <= saved.level <= MAX_LEVEL
                and len(saved.moves) <= MAX_MOVES):
            raise ValueError("número, nivel o ataques fuera de rango")
        return saved
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
        raise SaveError(str(e)) from e
