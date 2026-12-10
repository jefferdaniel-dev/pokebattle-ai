from unittest import mock

import pytest

from pokebattle import game
from pokebattle.players import HumanPlayer, Player


class Fixed(Player):
    def __init__(self, ident):
        self.ident = ident
        self.seen_opponent = "unset"

    def choose_pokemon(self, opponent=None):
        self.seen_opponent = opponent
        return self.ident


@pytest.fixture
def offline(make_pokemon):
    """El juego sin internet, sin esperas y sin abrir imágenes. Cada batalla crea Pokémon nuevos."""
    pokes = {"1": ("Uno", 90), "2": ("Dos", 10)}

    def get_pokemon(ident):
        name, speed = pokes[str(ident)]
        return make_pokemon(int(ident), name, speed=speed)

    with mock.patch.object(game, "get_pokemon", side_effect=get_pokemon), \
         mock.patch.object(game, "get_known_moves", side_effect=lambda p: p.moves), \
         mock.patch("pokebattle.ui.time.sleep"), mock.patch("pokebattle.ui.os.system"), \
         mock.patch("pokebattle.ui.show_image"):
        yield


def test_full_game_two_rounds_then_exit(offline, capsys):
    again = iter(["s", "n"])

    def ask(prompt):
        if "ataque" in prompt:
            return "1"
        return "1" if "Pokémon" in prompt else next(again)

    rival = Fixed(2)
    game.main(rival=rival, ask=ask)
    out = capsys.readouterr().out
    assert out.count("¡Tu Uno ganó!") == 2  # iguales en todo, pero Uno es más rápido
    assert "¿Qué debe hacer Uno?" in out and "Dos usó Placaje." in out
    assert "Hasta luego" in out
    assert rival.seen_opponent.name == "Uno"


def test_ctrl_c_exits_cleanly(offline, capsys):
    game.main(human=Fixed(1), rival=Fixed(2), ask=mock.Mock(side_effect=KeyboardInterrupt))
    assert "Hasta luego" in capsys.readouterr().out


def test_human_is_asked_again_until_the_move_is_valid(make_pokemon, capsys):
    me = make_pokemon()
    answers = iter(["", "0", "2", "fuego", " 1 "])
    chosen = HumanPlayer(lambda _: next(answers)).choose_move(me.moves, me, make_pokemon())
    assert chosen is me.moves[0]
    assert capsys.readouterr().out.count("Escribe el número") == 4


def test_unknown_pokemon_shows_error(capsys):
    with mock.patch.object(game, "get_pokemon", side_effect=game.PokemonNotFound("x")):
        game.play_round(Fixed("x"), Fixed(1))
    assert "No se encontró" in capsys.readouterr().out
