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
    assert p.max_hp == p.hp == 35 and p.speed == 90 and p.efforts["speed"] == 2


def test_get_pokemon_ok():
    with mock.patch("requests.get", return_value=fake_response(data=SAMPLE)) as get:
        assert api.get_pokemon(" Pikachu ").name == "Pikachu"
    assert get.call_args[0][0].endswith("/pikachu")


def test_get_pokemon_not_found():
    with mock.patch("requests.get", return_value=fake_response(status=404)):
        with pytest.raises(api.PokemonNotFound):
            api.get_pokemon(999999)
