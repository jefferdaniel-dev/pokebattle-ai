"""Una batalla completa: carga los Pokémon y la muestra en pantalla. La usan todos los modos."""
from typing import Optional

import requests

from . import ui
from .api import PokemonNotFound, get_known_moves, get_pokemon
from .battle import run_battle
from .models import DEFAULT_LEVEL, Pokemon
from .moves import choose_moves
from .players import Player


def load(player: Player, opponent: Optional[Pokemon] = None, level: int = DEFAULT_LEVEL) -> Optional[Pokemon]:
    """Trae el Pokémon que elige el jugador, ya con sus ataques. None si no se pudo."""
    try:
        pokemon = get_pokemon(player.choose_pokemon(opponent), level)
        pokemon.moves = choose_moves(pokemon, get_known_moves(pokemon))
        return pokemon
    except PokemonNotFound:
        print("Error: No se encontró un Pokémon con ese código.")
    except requests.RequestException as e:
        print(f"Error en la solicitud: {e}")
    return None


def fight(mine: Pokemon, theirs: Pokemon, human: Player, rival: Player) -> bool:
    """Juega la batalla en pantalla. Devuelve True si ganó mine."""
    ui.draw_battle(mine, theirs)
    turns = []

    def on_turn(turn):
        turns.append(turn)
        ui.draw_battle(mine, theirs, turns)

    winner = run_battle(mine, theirs, human.choose_move, rival.choose_move, on_turn).winner
    ui.announce(winner, mine)
    return winner is mine
