from pokebattle.models import Move
from pokebattle.moves import choose_moves


def move(move_id, type_="Normal", power=50, accuracy=100, category="physical"):
    return Move(move_id, move_id, type_, category, power, accuracy)


def ids(moves):
    return [m.id for m in moves]


def test_best_of_each_type_goes_before_a_second_of_the_same_type(make_pokemon):
    known = [move("fire-1", "Fire", 90), move("fire-2", "Fire", 80), move("rock", "Rock", 40),
             move("ice", "Ice", 30), move("bug", "Bug", 20)]
    assert ids(choose_moves(make_pokemon(), known)) == ["fire-1", "rock", "ice", "bug"]


def test_fills_with_repeated_types_when_there_is_no_variety(make_pokemon):
    known = [move("a", power=40), move("b", power=60), move("c", "Fire", 30)]
    assert ids(choose_moves(make_pokemon(), known)) == ["b", "c", "a"]


def test_prefers_own_type(make_pokemon):  # make_pokemon crea Pokémon de tipo Normal
    known = [move("fire", "Fire", 60), move("own", "Normal", 50)]
    assert ids(choose_moves(make_pokemon(), known)) == ["own", "fire"]


def test_uses_the_matching_attack_stat(make_pokemon):
    known = [move("special", "Fire", 60, category="special"), move("physical", "Rock", 50)]
    assert ids(choose_moves(make_pokemon(attack=100), known)) == ["physical", "special"]


def test_move_that_never_misses_counts_as_full_accuracy(make_pokemon):
    known = [move("misses", "Fire", 60, accuracy=50), move("never-misses", "Rock", 50, accuracy=None)]
    assert ids(choose_moves(make_pokemon(), known)) == ["never-misses", "misses"]


def test_ignores_status_and_excluded_moves(make_pokemon):
    known = [move("growl", power=None, category="status"), move("hyper-beam", power=150)]
    assert choose_moves(make_pokemon(), known) == []
