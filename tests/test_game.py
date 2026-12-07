from unittest import mock

from pokebattle import game
from pokebattle.players import Player


class Fixed(Player):
    def __init__(self, ident):
        self.ident = ident
        self.seen_opponent = "unset"

    def choose_pokemon(self, opponent=None):
        self.seen_opponent = opponent
        return self.ident


def test_full_game_two_rounds_then_exit(make_pokemon, capsys):
    pokes = {"1": make_pokemon(1, "Uno", speed=90), "2": make_pokemon(2, "Dos", speed=10)}

    def fake_get(ident):
        return pokes[str(ident)]

    answers = iter(["s", "n"])
    rival = Fixed(2)
    with mock.patch.object(game, "get_pokemon", side_effect=lambda i: fake_get(i)), \
         mock.patch("pokebattle.ui.time.sleep"), mock.patch("pokebattle.ui.os.system"), \
         mock.patch("pokebattle.ui.show_image"):
        # El HP se reinicia porque cada ronda vuelve a cargar el Pokémon
        pokes_copy = dict(pokes)
        game.get_pokemon.side_effect = lambda i: make_pokemon(int(i), pokes_copy[str(i)].name,
                                                               speed=pokes_copy[str(i)].speed)
        game.main(human=Fixed(1), rival=rival, ask=lambda _: next(answers))
    out = capsys.readouterr().out
    assert out.count("wins") + out.count("Lost") == 2
    assert "Hasta luego" in out
    assert rival.seen_opponent is not None and rival.seen_opponent.name == "Uno"


def test_unknown_pokemon_shows_error(capsys):
    with mock.patch.object(game, "get_pokemon", side_effect=game.PokemonNotFound("x")):
        game.play_round(Fixed("x"), Fixed(1))
    assert "No se encontró" in capsys.readouterr().out
