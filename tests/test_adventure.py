import random

import pytest
import requests

from pokebattle import adventure, storage
from pokebattle.models import Evolution, Move, Species

TABLE = {level: level ** 3 for level in range(1, 101)}
MOVES = {move_id: Move(move_id, move_id.capitalize(), "Fire", "special", power, 100)
         for move_id, power in [("tackle", 40), ("ember", 40), ("fang", 65), ("wing", 60), ("growl", None)]}


@pytest.fixture
def world(make_pokemon, quiet_ui, monkeypatch):
    """Charmander (4) evoluciona a Charmeleon (5) al nivel 16."""
    def get_pokemon(ident, level):
        pokemon = make_pokemon(ident, {4: "Charmander", 5: "Charmeleon"}[ident])
        pokemon.level, pokemon.learnset = level, {4: {"ember": 6, "growl": 6}, 5: {"wing": 0}}[ident]
        return pokemon

    species = {4: Species(TABLE, [Evolution(5, 16)]), 5: Species(TABLE, [])}
    monkeypatch.setattr(adventure, "get_pokemon", get_pokemon)
    monkeypatch.setattr(adventure, "get_species", species.__getitem__)
    monkeypatch.setattr(adventure, "get_move", MOVES.__getitem__)
    return get_pokemon


def win(world, level, rival_experience, ask=None):
    """Vence a un rival de nivel 7, así que la experiencia ganada es rival_experience."""
    mine, loser = world(4, level), world(4, 7)
    mine.experience, loser.base_experience = TABLE[level], rival_experience
    return adventure.reward(mine, loser, ask, random.Random(0))


def test_winning_levels_up_learns_and_saves(world, capsys):
    pokemon = win(world, 5, 100)
    assert pokemon.level == 6
    assert [m.id for m in pokemon.moves] == ["tackle", "ember"]  # growl no hace daño
    assert storage.load() == storage.SavedPokemon(4, "Charmander", 6, 225, ["tackle", "ember"])
    out = capsys.readouterr().out
    assert "subió al nivel 6" in out and "aprendió Ember" in out and "Le faltan 118 puntos" in out


def test_evolves_and_keeps_its_progress(world, capsys):
    pokemon = win(world, 15, 800)
    assert (pokemon.name, pokemon.level, pokemon.experience) == ("Charmeleon", 16, TABLE[15] + 800)
    assert [m.id for m in pokemon.moves] == ["tackle", "wing"]
    assert storage.load().name == "Charmeleon"
    assert "¡Charmander evolucionó a Charmeleon!" in capsys.readouterr().out


def test_losing_internet_after_winning_keeps_the_experience(world, monkeypatch):
    def no_network(_):
        raise requests.ConnectionError("sin red")

    monkeypatch.setattr(adventure, "get_move", no_network)
    assert win(world, 5, 100).level == 6
    assert storage.load().experience == 225


def test_losing_internet_while_evolving_does_not_undo_the_evolution(world, monkeypatch):
    def no_network(_):
        raise requests.ConnectionError("sin red")

    monkeypatch.setattr(adventure, "get_move", no_network)
    assert win(world, 15, 800).name == storage.load().name == "Charmeleon"


@pytest.mark.parametrize("answer, expected", [("2", ["a", "fang", "c", "d"]), ("0", ["a", "b", "c", "d"])])
def test_with_four_moves_the_player_decides(world, answer, expected):
    pokemon = world(4, 20)
    pokemon.moves = [Move(i, i, "Normal", "physical", 40, 100) for i in "abcd"]
    adventure.learn(pokemon, ["fang"], lambda _: answer)
    assert [m.id for m in pokemon.moves] == expected


def test_continue_restores_the_saved_pokemon(world):
    saved = win(world, 5, 100)
    pokemon = adventure.continue_game()
    assert (pokemon.id, pokemon.level, pokemon.experience) == (saved.id, saved.level, saved.experience)
    assert [m.id for m in pokemon.moves] == ["tackle", "ember"]
