"""Bucle principal del juego: une jugadores, API, batalla e interfaz."""
import requests

from . import ui
from .api import PokemonNotFound, get_known_moves, get_pokemon
from .battle import run_battle
from .moves import choose_moves
from .players import HumanPlayer, Player, RandomPlayer


def load(player: Player, opponent=None):
    """Trae el Pokémon que elige el jugador, ya con sus ataques. None si no se pudo."""
    try:
        pokemon = get_pokemon(player.choose_pokemon(opponent))
        pokemon.moves = choose_moves(pokemon, get_known_moves(pokemon))
        return pokemon
    except PokemonNotFound:
        print("Error: No se encontró un Pokémon con ese código.")
    except requests.RequestException as e:
        print(f"Error en la solicitud: {e}")
    return None


def play_round(human: Player, rival: Player):
    mine = load(human)
    if mine is None:
        return
    theirs = load(rival, opponent=mine)
    if theirs is None:
        return
    ui.draw_battle(mine, theirs)
    turns = []

    def on_turn(turn):
        turns.append(turn)
        ui.draw_battle(mine, theirs, turns)

    result = run_battle(mine, theirs, human.choose_move, rival.choose_move, on_turn)
    ui.announce(result.winner, mine)


def main(human: Player = None, rival: Player = None, ask=input):
    human = human or HumanPlayer(ask)
    rival = rival or RandomPlayer()
    try:
        while True:
            ui.clear()
            play_round(human, rival)
            if ask("\n¿Deseas una batalla nueva? (s/n): ").strip().lower() == "n":
                break
    except KeyboardInterrupt:  # Ctrl+C: salir a mitad de una batalla
        print()
    print("Saliendo del programa. ¡Hasta luego!")
