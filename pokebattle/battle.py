"""Lógica de batalla, sin nada de consola: se puede probar y reutilizar."""
import random
from dataclasses import dataclass
from typing import Callable, List, Optional

from .models import Pokemon

LEVEL = 50
POWER = 20


def calculate_damage(attacker: Pokemon, defender: Pokemon, level: int = LEVEL, power: int = POWER) -> float:
    """Fórmula simplificada de daño de los juegos de Pokémon."""
    defense = max(defender.defense, 1)
    return (((2 * level / 5 + 2) * power * attacker.attack / defense) / 50) + 2


@dataclass
class Turn:
    attacker: Pokemon
    defender: Pokemon
    damage: float


@dataclass
class BattleResult:
    winner: Pokemon
    loser: Pokemon
    turns: List[Turn]


def first_attacker(a: Pokemon, b: Pokemon, rng: random.Random) -> Pokemon:
    """Ataca primero el más rápido. Si empatan, se decide al azar."""
    if a.speed != b.speed:
        return a if a.speed > b.speed else b
    return rng.choice([a, b])


def run_battle(
    a: Pokemon,
    b: Pokemon,
    on_turn: Optional[Callable[[Turn], None]] = None,
    rng: Optional[random.Random] = None,
) -> BattleResult:
    """Pelean por turnos alternados hasta que uno se debilita."""
    rng = rng or random.Random()
    attacker = first_attacker(a, b, rng)
    defender = b if attacker is a else a
    turns: List[Turn] = []
    while True:
        damage = calculate_damage(attacker, defender)
        defender.take_damage(damage)
        turn = Turn(attacker, defender, damage)
        turns.append(turn)
        if on_turn:
            on_turn(turn)
        if defender.is_fainted:
            return BattleResult(winner=attacker, loser=defender, turns=turns)
        attacker, defender = defender, attacker
