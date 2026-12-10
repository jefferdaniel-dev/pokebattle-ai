from unittest import mock

import pytest
import requests

from pokebattle import game, match, storage
from pokebattle.players import HumanPlayer, Player


class Fixed(Player):
    def __init__(self, ident):
        self.ident = ident
        self.seen_opponent = "unset"

    def choose_pokemon(self, opponent=None):
        self.seen_opponent = opponent
        return self.ident


@pytest.fixture
def offline(make_pokemon, quiet_ui, monkeypatch):
    """El juego sin internet. Cada batalla crea Pokémon nuevos."""
    pokes = {"1": ("Uno", 90), "2": ("Dos", 10)}

    def get_pokemon(ident, level):
        name, speed = pokes[str(ident)]
        return make_pokemon(int(ident), name, speed=speed)

    monkeypatch.setattr(match, "get_pokemon", get_pokemon)
    monkeypatch.setattr(match, "get_known_moves", lambda p: p.moves)


def answering(**answers):
    """ask de mentira: responde según una palabra de la pregunta, en orden."""
    pending = {word: iter(values) for word, values in answers.items()}

    def ask(prompt):
        return next(next(values for word, values in pending.items() if word in prompt))
    return ask


def test_two_quick_battles_then_exit(offline, capsys):
    rival = Fixed(2)
    ask = answering(opción=["1", "0"], Pokémon=["1", "1"], ataque=["1"] * 99, nueva=["s", "n"])
    game.main(rival=rival, ask=ask)
    out = capsys.readouterr().out
    assert out.count("¡Tu Uno ganó!") == 2  # iguales en todo, pero Uno es más rápido
    assert "¿Qué debe hacer Uno?" in out and "Dos usó Placaje." in out
    assert "Hasta luego" in out
    assert rival.seen_opponent.name == "Uno"
    assert not storage.exists()  # la batalla rápida no guarda nada


def test_ctrl_c_exits_cleanly(quiet_ui, capsys):
    game.main(ask=mock.Mock(side_effect=KeyboardInterrupt))
    assert "Hasta luego" in capsys.readouterr().out


def test_continue_only_appears_with_a_saved_game(quiet_ui, make_pokemon, capsys):
    game.main(ask=answering(opción=["3", "0"]))  # 3 no existe todavía: vuelve a preguntar
    assert "Continuar" not in capsys.readouterr().out
    storage.save(make_pokemon(4, "Charmander"))
    game.main(ask=answering(opción=["0"]))
    assert "3. Continuar: Charmander, nivel 50" in capsys.readouterr().out


def test_new_game_does_not_replace_the_saved_one_without_a_yes(quiet_ui, make_pokemon):
    storage.save(make_pokemon(4, "Charmander"))
    game.main(ask=answering(opción=["2", "0"], reemplazar=[""]))
    assert storage.load().name == "Charmander"


def test_damaged_save_is_reported_and_kept(quiet_ui, save_path, capsys):
    save_path.parent.mkdir()
    save_path.write_text("{", encoding="utf-8")
    game.main(ask=answering(opción=["0"]))
    out = capsys.readouterr().out
    assert "No se pudo leer tu partida" in out and "Continuar" not in out
    assert save_path.read_text(encoding="utf-8") == "{"


def test_without_internet_goes_back_to_the_menu(quiet_ui, make_pokemon, capsys):
    storage.save(make_pokemon(4, "Charmander"))
    with mock.patch("requests.get", side_effect=requests.ConnectionError("sin red")):
        game.main(ask=answering(opción=["3", "0"]))
    assert "sin red" in capsys.readouterr().out


def test_human_is_asked_again_until_the_move_is_valid(make_pokemon, capsys):
    me = make_pokemon()
    answers = iter(["", "0", "2", "fuego", " 1 "])
    chosen = HumanPlayer(lambda _: next(answers)).choose_move(me.moves, me, make_pokemon())
    assert chosen is me.moves[0]
    assert capsys.readouterr().out.count("Escribe un número") == 4


def test_unknown_pokemon_shows_error(capsys):
    with mock.patch.object(match, "get_pokemon", side_effect=match.PokemonNotFound("x")):
        assert match.load(Fixed("x")) is None
    assert "No se encontró" in capsys.readouterr().out
