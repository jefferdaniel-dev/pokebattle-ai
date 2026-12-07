import random

from pokebattle.battle import calculate_damage, first_attacker, run_battle


def test_damage_formula(make_pokemon):
    a = make_pokemon(attack=100)
    d = make_pokemon(defense=100)
    assert round(calculate_damage(a, d), 4) == round(((22 * 20 * 1.0) / 50) + 2, 4)


def test_damage_with_zero_defense_does_not_crash(make_pokemon):
    assert calculate_damage(make_pokemon(), make_pokemon(defense=0)) > 0


def test_faster_attacks_first(make_pokemon):
    fast, slow = make_pokemon(speed=100), make_pokemon(speed=10)
    assert first_attacker(slow, fast, random.Random(0)) is fast


def test_turns_alternate_and_battle_ends(make_pokemon):
    a = make_pokemon(name="A", speed=90)
    b = make_pokemon(name="B", speed=10)
    result = run_battle(a, b, rng=random.Random(0))
    attackers = [t.attacker.name for t in result.turns]
    assert attackers[0] == "A"
    assert all(x != y for x, y in zip(attackers, attackers[1:]))
    assert result.loser.is_fainted and not result.winner.is_fainted


def test_weak_vs_tank_still_finishes(make_pokemon):
    weak = make_pokemon(attack=5, hp=255, defense=230)
    tank = make_pokemon(attack=5, hp=255, defense=230)
    result = run_battle(weak, tank, rng=random.Random(1))
    assert len(result.turns) > 100  # sin recursión: no revienta la pila


def test_on_turn_callback(make_pokemon):
    seen = []
    run_battle(make_pokemon(), make_pokemon(), on_turn=seen.append, rng=random.Random(2))
    assert seen
