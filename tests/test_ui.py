import pytest

from pokebattle import ui
from pokebattle.battle import Turn
from pokebattle.models import Move


@pytest.mark.parametrize("types, hit, damage, expected", [
    (["Normal"], True, 30, "A usó Ascuas. (-30 HP)"),
    (["Grass"], True, 60, "A usó Ascuas. ¡Es muy eficaz! (-60 HP)"),
    (["Water"], True, 15, "A usó Ascuas. Es poco eficaz. (-15 HP)"),
    (["Grass"], False, 0, "A usó Ascuas. ¡Pero falló!"),
])
def test_turn_text(make_pokemon, types, hit, damage, expected):
    defender = make_pokemon(name="B")
    defender.types = types
    ember = Move("ember", "Ascuas", "Fire", "special", 40, 100)
    assert ui.turn_text(Turn(1, make_pokemon(name="A"), defender, ember, hit, damage)) == expected


def test_screen_only_shows_the_last_round(make_pokemon, capsys, monkeypatch):
    monkeypatch.setattr(ui, "clear", lambda: None)
    monkeypatch.setattr(ui.time, "sleep", lambda _: None)
    a, b = make_pokemon(name="A"), make_pokemon(name="B")
    tackle = a.moves[0]
    ui.draw_battle(a, b, [Turn(1, a, b, tackle, True, 11), Turn(1, b, a, tackle, True, 12),
                          Turn(2, a, b, tackle, True, 13)])
    out = capsys.readouterr().out
    assert "-13 HP" in out and "-11 HP" not in out and "-12 HP" not in out
