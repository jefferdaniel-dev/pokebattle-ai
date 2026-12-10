from pokebattle import progress
from pokebattle.models import Evolution, Species

TABLE = {level: level ** 3 for level in range(1, 101)}


def at_level(make_pokemon, level, **learnset):
    pokemon = make_pokemon()
    pokemon.level, pokemon.experience, pokemon.learnset = level, TABLE[level], learnset
    return pokemon


def test_experience_depends_on_species_and_level(make_pokemon):
    pikachu = at_level(make_pokemon, 5)
    pikachu.base_experience = 112
    assert progress.experience_for_defeating(pikachu) == 80


def test_level_goes_up_only_when_it_reaches_the_table(make_pokemon):
    pokemon = at_level(make_pokemon, 5)  # 125; el nivel 6 pide 216
    progress.gain_experience(pokemon, 90, TABLE)
    assert (pokemon.level, pokemon.experience) == (5, 215)
    progress.gain_experience(pokemon, 1, TABLE)
    assert pokemon.level == 6


def test_can_gain_several_levels_and_stops_at_100(make_pokemon):
    pokemon = at_level(make_pokemon, 5)
    progress.gain_experience(pokemon, 400, TABLE)
    assert pokemon.level == 8
    progress.gain_experience(pokemon, 10 ** 9, TABLE)
    assert (pokemon.level, pokemon.experience) == (100, TABLE[100])


def test_new_moves_are_those_between_both_levels(make_pokemon):
    pokemon = at_level(make_pokemon, 12, scratch=1, fang=12, ember=8, slash=13, smoke=7)
    assert progress.moves_learned_between(pokemon, 7) == ["ember", "fang"]


def test_moves_on_evolving(make_pokemon):
    pokemon = at_level(make_pokemon, 16, wing=0, ember=1, fang=16, slash=20)
    assert progress.moves_learned_on_evolving(pokemon) == ["wing", "fang"]


def test_evolves_from_the_minimum_level(make_pokemon):
    species = Species(TABLE, [Evolution(5, 16)])
    assert progress.possible_evolutions(at_level(make_pokemon, 15), species) == []
    assert progress.possible_evolutions(at_level(make_pokemon, 16), species) == [5]
