"""Jugadores: quién elige el Pokémon de cada lado.

Para crear un rival nuevo (por ejemplo con IA), hereda de Player e
implementa choose_pokemon. La batalla no necesita cambiar.
"""
import random
from typing import Callable, Optional

from .api import MAX_POKEMON_ID
from .models import Pokemon


class Player:
    name = "Jugador"

    def choose_pokemon(self, opponent: Optional[Pokemon] = None):
        """Devuelve el número o nombre del Pokémon elegido.

        opponent es el Pokémon del rival si ya se conoce, para que un
        jugador inteligente pueda elegir con esa información.
        """
        raise NotImplementedError


class HumanPlayer(Player):
    name = "Tú"

    def __init__(self, ask: Callable[[str], str] = input):
        self.ask = ask

    def choose_pokemon(self, opponent=None):
        return self.ask("Ingresa el código o nombre de tu Pokémon: ").strip()


class RandomPlayer(Player):
    name = "Máquina"

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()

    def choose_pokemon(self, opponent=None):
        return self.rng.randint(1, MAX_POKEMON_ID)
