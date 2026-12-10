from unittest import mock

import pytest

from pokebattle import api

SAMPLE = {
    "id": 25, "name": "pikachu",
    "types": [{"type": {"name": "electric"}}],
    "stats": [
        {"stat": {"name": "hp"}, "base_stat": 35, "effort": 0},
        {"stat": {"name": "attack"}, "base_stat": 55, "effort": 0},
        {"stat": {"name": "defense"}, "base_stat": 40, "effort": 0},
        {"stat": {"name": "speed"}, "base_stat": 90, "effort": 2},
    ],
}


def fake_response(status=200, data=None):
    r = mock.Mock(status_code=status)
    r.json.return_value = data
    r.raise_for_status.return_value = None
    return r


def test_parse_pokemon():
    p = api.parse_pokemon(SAMPLE)
    assert (p.name, p.id, p.types) == ("Pikachu", 25, ["Electric"])
    assert p.max_hp == p.hp == 95  # 35 de base a nivel 50
    assert p.stats["speed"] == 90 and p.efforts["speed"] == 2


def test_get_pokemon_ok():
    with mock.patch("requests.get", return_value=fake_response(data=SAMPLE)) as get:
        assert api.get_pokemon(" Pikachu ").name == "Pikachu"
    assert get.call_args[0][0].endswith("/pikachu")


def test_level_sets_the_starting_hp():
    p = api.parse_pokemon(SAMPLE, level=5)
    assert p.level == 5 and p.hp == p.max_hp == 18


def test_empty_name_is_not_found():
    with pytest.raises(api.PokemonNotFound):
        api.get_pokemon("  ")


def test_get_pokemon_not_found():
    with mock.patch("requests.get", return_value=fake_response(status=404)):
        with pytest.raises(api.PokemonNotFound):
            api.get_pokemon(999999)


def learned(move, *details):
    return {"move": {"name": move}, "version_group_details": [
        {"version_group": {"name": group}, "move_learn_method": {"name": method}, "level_learned_at": level}
        for group, method, level in details]}


def test_learnset_uses_a_single_game_and_only_level_up():
    moves = [
        learned("ember", ("ultra-sun-ultra-moon", "level-up", 7), ("sword-shield", "level-up", 4)),
        learned("fly", ("sword-shield", "machine", 0)),
        learned("metal-claw", ("ultra-sun-ultra-moon", "level-up", 13)),
    ]
    assert api.parse_learnset(moves) == {"ember": 4}


def test_learnset_falls_back_to_the_previous_game():
    moves = [learned("ember", ("ultra-sun-ultra-moon", "level-up", 7), ("red-blue", "level-up", 9))]
    assert api.parse_learnset(moves) == {"ember": 7}


def test_known_moves_only_includes_those_learned_by_level(make_pokemon):
    pokemon = make_pokemon()
    pokemon.learnset = {"scratch": 1, "ember": 4, "flamethrower": 24}
    with mock.patch.object(api, "get_move", side_effect=lambda move_id: move_id):
        pokemon.level = 3
        assert api.get_known_moves(pokemon) == ["scratch"]
        pokemon.level = 4
        assert api.get_known_moves(pokemon) == ["scratch", "ember"]


def test_parse_move_uses_spanish_name():
    move = api.parse_move({
        "name": "ember", "names": [{"language": {"name": "es"}, "name": "Ascuas"}],
        "type": {"name": "fire"}, "damage_class": {"name": "special"}, "power": 40, "accuracy": 100,
    })
    assert (move.id, move.name, move.type, move.category) == ("ember", "Ascuas", "Fire", "special")


def stage(species_id, *children, **detail):
    base = {"trigger": {"name": "level-up"}, "min_level": None, "region": None, "required_pokemon_form": None}
    return {"species": {"url": f"https://pokeapi.co/api/v2/pokemon-species/{species_id}/"},
            "evolution_details": [dict(base, **detail)] if detail else [], "evolves_to": list(children)}


def test_evolutions_are_only_the_next_stage():
    chain = stage(4, stage(5, stage(6, min_level=36), min_level=16))
    assert api.parse_evolutions(chain, 4) == [api.Evolution(5, 16)]
    assert api.parse_evolutions(chain, 5) == [api.Evolution(6, 36)]
    assert api.parse_evolutions(chain, 6) == []


def test_evolutions_ignore_stones_and_regional_forms():
    chain = stage(
        52,
        stage(53, trigger={"name": "use-item"}),
        stage(863, min_level=28, required_pokemon_form={"name": "meowth-galar"}),
        stage(110, min_level=35, region={"name": "galar"}),
        stage(413, min_level=20, required_pokemon_form={"name": "burmy-plant"}),
    )
    assert api.parse_evolutions(chain, 52) == [api.Evolution(413, 20)]
