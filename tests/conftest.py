import pytest

from pokebattle import storage
from pokebattle.models import Move, Pokemon

TACKLE = Move("tackle", "Placaje", "Normal", "physical", power=40, accuracy=100)


def make(pid=1, name="Test", hp=100, attack=50, defense=50, speed=50, moves=None):
    return Pokemon(
        id=pid, name=name, types=["Normal"],
        stats={"hp": hp, "attack": attack, "defense": defense,
               "special-attack": 50, "special-defense": 50, "speed": speed},
        moves=[TACKLE] if moves is None else moves,
    )


@pytest.fixture
def make_pokemon():
    return make


@pytest.fixture(autouse=True)
def save_path(tmp_path, monkeypatch):
    """Cada prueba usa su propio archivo de partida, nunca el de quien juega."""
    path = tmp_path / "saves" / "partida.json"
    monkeypatch.setattr(storage, "PATH", path)
    return path


@pytest.fixture
def quiet_ui(monkeypatch):
    """Sin esperas, sin borrar la pantalla y sin abrir imágenes."""
    monkeypatch.setattr("pokebattle.ui.clear", lambda: None)
    monkeypatch.setattr("pokebattle.ui.time.sleep", lambda _: None)
    monkeypatch.setattr("pokebattle.ui.show_image", lambda _: None)
