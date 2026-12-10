import random

from pokebattle.battle import STRUGGLE, available_moves, first_attacker, move_damage, run_battle
from pokebattle.models import Move


def move(type_="Fire", category="physical", power=80, accuracy=100):
    return Move("test", "Test", type_, category, power, accuracy)


def first(moves, me, opponent):
    return moves[0]


def fight(a, b, seed=0, **kwargs):
    return run_battle(a, b, first, first, rng=random.Random(seed), **kwargs)


def test_stats_grow_with_level(make_pokemon):
    p = make_pokemon(hp=78, attack=84)
    assert (p.stat_at_level("hp"), p.stat_at_level("attack")) == (138, 89)  # nivel 50
    p.level = 5
    assert (p.stat_at_level("hp"), p.stat_at_level("attack")) == (22, 13)


def test_move_damage_applies_own_type_and_effectiveness(make_pokemon):
    attacker, normal, grass, ghost = (make_pokemon() for _ in range(4))
    grass.types, ghost.types = ["Grass"], ["Ghost"]
    base = 22 * 80 / 50 + 2
    assert move_damage(attacker, normal, move("Fire")) == int(base)
    assert move_damage(attacker, grass, move("Fire")) == int(base * 2)
    assert move_damage(attacker, normal, move("Normal")) == int(base * 1.5)
    assert move_damage(attacker, ghost, move("Normal")) == 0


def test_special_moves_use_special_stats(make_pokemon):
    attacker, defender = make_pokemon(attack=150), make_pokemon(defense=150)
    special = move_damage(attacker, defender, move(category="special"))
    assert special == int(22 * 80 / 50 + 2)  # ignora el ataque y la defensa físicos


def test_faster_attacks_first(make_pokemon):
    fast, slow = make_pokemon(speed=100), make_pokemon(speed=10)
    assert first_attacker(slow, fast, random.Random(0)) is fast


def test_turns_alternate_and_battle_ends(make_pokemon):
    result = fight(make_pokemon(name="B", speed=10), make_pokemon(name="A", speed=90))
    attackers = [t.attacker.name for t in result.turns]
    assert attackers[0] == "A"
    assert all(x != y for x, y in zip(attackers, attackers[1:]))
    assert result.loser.is_fainted and not result.winner.is_fainted


def test_fainted_pokemon_does_not_attack(make_pokemon):
    fast = make_pokemon(name="A", speed=90, moves=[move(power=999)])
    result = fight(fast, make_pokemon(name="B", speed=10))
    assert [t.attacker.name for t in result.turns] == ["A"]


def test_each_side_uses_the_move_it_chooses(make_pokemon):
    strong, weak = move("Fire", power=90), move("Rock", power=20)
    a, b = make_pokemon(name="A", moves=[weak, strong]), make_pokemon(name="B", moves=[weak, strong])
    result = run_battle(a, b, lambda moves, me, opponent: moves[1], first, rng=random.Random(0))
    assert all(t.move is (strong if t.attacker is a else weak) for t in result.turns)


def test_moves_can_miss(make_pokemon):
    a = make_pokemon(name="A", moves=[move(accuracy=50)])
    result = fight(a, make_pokemon(name="B", hp=255, attack=1))
    mine = [t for t in result.turns if t.attacker is a]
    assert {t.hit for t in mine} == {True, False}
    assert all((t.damage > 0) == t.hit for t in mine)


def test_struggle_only_when_no_move_works(make_pokemon):
    normal, ghost = make_pokemon(), make_pokemon(moves=[])
    ghost.types = ["Ghost"]
    assert available_moves(normal, ghost) == [STRUGGLE]   # Placaje no afecta a un fantasma
    assert available_moves(ghost, normal) == [STRUGGLE]   # no conoce ataques
    assert available_moves(normal, normal) == normal.moves
    assert fight(normal, ghost).loser.is_fainted


def test_weak_vs_tank_still_finishes(make_pokemon):
    weak, tank = (make_pokemon(attack=5, hp=255, defense=230) for _ in range(2))
    result = fight(weak, tank)
    assert len(result.turns) > 100  # sin recursión: no revienta la pila


def test_on_turn_callback(make_pokemon):
    seen = []
    result = fight(make_pokemon(), make_pokemon(), on_turn=seen.append)
    assert seen == result.turns
