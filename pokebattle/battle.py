"""Lógica de batalla, sin nada de consola: se puede probar y reutilizar."""
import random
from dataclasses import dataclass
from typing import Callable, List, Optional

from .models import Move, Pokemon
from .moves import SAME_TYPE_BONUS
from .type_chart import TYPELESS, effectiveness

# Se usa cuando ningún ataque sirve contra el rival; así la batalla siempre puede terminar.
STRUGGLE = Move("struggle", "Forcejeo", TYPELESS, "physical", power=50, accuracy=None)

# Recibe los ataques disponibles, el Pokémon propio y el rival; devuelve uno de esos ataques.
MoveChooser = Callable[[List[Move], Pokemon, Pokemon], Move]


def move_damage(attacker: Pokemon, defender: Pokemon, move: Move) -> int:
    """Daño de un ataque que acierta: cuenta el nivel, el tipo propio y la efectividad."""
    multiplier = effectiveness(move.type, defender.types)
    if multiplier == 0:
        return 0
    prefix = "special-" if move.category == "special" else ""
    attack = attacker.stat_at_level(prefix + "attack")
    defense = defender.stat_at_level(prefix + "defense")
    damage = (2 * attacker.level / 5 + 2) * (move.power or 0) * attack / defense / 50 + 2
    bonus = SAME_TYPE_BONUS if move.type in attacker.types else 1
    return max(1, int(damage * bonus * multiplier))


def available_moves(attacker: Pokemon, defender: Pokemon) -> List[Move]:
    """Los ataques del Pokémon, o solo Forcejeo si ninguno le hace daño a este rival."""
    if any(effectiveness(move.type, defender.types) > 0 for move in attacker.moves):
        return attacker.moves
    return [STRUGGLE]


@dataclass
class Turn:
    round: int
    attacker: Pokemon
    defender: Pokemon
    move: Move
    hit: bool
    damage: int


@dataclass
class BattleResult:
    winner: Pokemon
    loser: Pokemon
    turns: List[Turn]


def first_attacker(a: Pokemon, b: Pokemon, rng: random.Random) -> Pokemon:
    """Ataca primero el más rápido. Si empatan, se decide al azar."""
    speed_a, speed_b = a.stat_at_level("speed"), b.stat_at_level("speed")
    if speed_a != speed_b:
        return a if speed_a > speed_b else b
    return rng.choice([a, b])


def run_battle(
    a: Pokemon,
    b: Pokemon,
    choose_a: MoveChooser,
    choose_b: MoveChooser,
    on_turn: Optional[Callable[[Turn], None]] = None,
    rng: Optional[random.Random] = None,
) -> BattleResult:
    """Pelean por rondas hasta que uno se debilita.

    En cada ronda los dos eligen ataque sin saber el del otro, y luego ataca
    primero el más rápido. El segundo solo ataca si sigue en pie.
    """
    rng = rng or random.Random()
    turns: List[Turn] = []
    round_number = 0
    while True:
        round_number += 1
        attack_a = (a, b, choose_a(available_moves(a, b), a, b))
        attack_b = (b, a, choose_b(available_moves(b, a), b, a))
        order = [attack_a, attack_b] if first_attacker(a, b, rng) is a else [attack_b, attack_a]
        for attacker, defender, move in order:
            hit = move.accuracy is None or rng.random() * 100 < move.accuracy
            damage = move_damage(attacker, defender, move) if hit else 0
            defender.take_damage(damage)
            turn = Turn(round_number, attacker, defender, move, hit, damage)
            turns.append(turn)
            if on_turn:
                on_turn(turn)
            if defender.is_fainted:
                return BattleResult(winner=attacker, loser=defender, turns=turns)
