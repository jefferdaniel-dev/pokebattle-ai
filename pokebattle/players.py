"""Jugadores: quién elige el Pokémon y los ataques de cada lado.

Para crear un rival nuevo (por ejemplo con IA), hereda de Player e
implementa choose_pokemon y, si quieres que decida sus ataques, choose_move.
La batalla no necesita cambiar.
"""
import random
from typing import Callable, List, Optional

from . import ui
from .api import MAX_POKEMON_ID, get_pokemon
from .models import Move, Pokemon


class Player:
    name = "Jugador"

    def choose_pokemon(self, opponent: Optional[Pokemon] = None):
        """Devuelve el número o nombre del Pokémon elegido.

        opponent es el Pokémon del rival si ya se conoce, para que un
        jugador inteligente pueda elegir con esa información.
        """
        raise NotImplementedError

    def choose_move(self, moves: List[Move], me: Pokemon, opponent: Pokemon) -> Move:
        """Devuelve uno de los ataques de moves. Si no se cambia, elige al azar."""
        return random.choice(moves)


class HumanPlayer(Player):
    name = "Tú"

    def __init__(self, ask: Callable[[str], str] = input):
        self.ask = ask

    def choose_pokemon(self, opponent=None):
        return self.ask("Ingresa el código o nombre de tu Pokémon: ").strip()

    def choose_move(self, moves, me, opponent):
        ui.print_move_menu(me, moves)
        return moves[ui.ask_number(f"Elige un ataque (1-{len(moves)}): ", 1, len(moves), self.ask) - 1]


class RandomPlayer(Player):
    name = "Máquina"

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()

    def choose_pokemon(self, opponent=None):
        return self.rng.randint(1, MAX_POKEMON_ID)

    def choose_move(self, moves, me, opponent):
        return self.rng.choice(moves)


class EvenRival(RandomPlayer):
    """Rival de la aventura: entre varios al azar, saca el de fuerza más parecida a la tuya."""

    CANDIDATES = 3

    def choose_pokemon(self, opponent=None):
        candidates = [get_pokemon(super(EvenRival, self).choose_pokemon()) for _ in range(self.CANDIDATES)]
        return min(candidates, key=lambda p: abs(sum(p.stats.values()) - sum(opponent.stats.values()))).id
