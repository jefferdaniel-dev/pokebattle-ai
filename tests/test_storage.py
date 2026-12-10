import json

import pytest

from pokebattle import storage


def test_saved_game_comes_back_the_same(make_pokemon):
    pokemon = make_pokemon(4, "Charmander")
    pokemon.level, pokemon.experience = 12, 973
    storage.save(pokemon)
    assert storage.load() == storage.SavedPokemon(4, "Charmander", 12, 973, ["tackle"])


def test_failed_save_keeps_the_previous_game(make_pokemon, monkeypatch):
    storage.save(make_pokemon(4, "Charmander"))
    monkeypatch.setattr(storage.os, "replace", lambda *_: (_ for _ in ()).throw(OSError("disco lleno")))
    with pytest.raises(OSError):
        storage.save(make_pokemon(7, "Squirtle"))
    assert storage.load().name == "Charmander"


@pytest.mark.parametrize("change", [
    lambda data: data.update(version=99),
    lambda data: data.update(equipo=[]),
    lambda data: data["equipo"][0].pop("nivel"),
    lambda data: data["equipo"][0].update(nivel=500),
    lambda data: data["equipo"][0].update(id=0),
])
def test_invalid_save_raises_save_error(make_pokemon, save_path, change):
    storage.save(make_pokemon())
    data = json.loads(save_path.read_text(encoding="utf-8"))
    change(data)
    save_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(storage.SaveError):
        storage.load()
