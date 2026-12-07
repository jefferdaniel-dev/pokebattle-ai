"""Bucle principal del juego: une jugadores, API, batalla e interfaz."""
import requests

from . import ui
from .api import PokemonNotFound, get_pokemon
from .battle import run_battle
from .players import HumanPlayer, Player, RandomPlayer


def load(player: Player, opponent=None):
    try:
        return get_pokemon(player.choose_pokemon(opponent))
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
    result = run_battle(mine, theirs, on_turn=lambda _: ui.draw_battle(mine, theirs))
    ui.announce(result.winner, mine)


def main(human: Player = None, rival: Player = None, ask=input):
    human = human or HumanPlayer(ask)
    rival = rival or RandomPlayer()
    while True:
        ui.clear()
        play_round(human, rival)
        again = ask("\n¿Deseas una batalla nueva? (s/n): ").strip().lower()
        if again == "n":
            print("Saliendo del programa. ¡Hasta luego!")
            break
