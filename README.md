# POK API Automation

Juego de batallas Pokémon por consola en Python. Eliges tu Pokémon por su número, el rival se elige al azar desde la [PokeAPI](https://pokeapi.co/) y la batalla se juega por turnos según las estadísticas de cada uno (ataque, defensa, velocidad y HP).

![Demo: se abre la terminal, se lanza el juego con python main.py y se juegan dos batallas, primero con Tauros y luego con Mewtwo](assets/demo.gif)

> Proyecto personal de aprendizaje. Siguiente objetivo: que el rival sea un agente con IA (por ejemplo con LangGraph).

## Requisitos

- Python 3.8 o más nuevo
- Conexión a internet (el juego consulta la PokeAPI)

## Instalación

```bash
pip install -r requirements.txt
```

Si `pip` instala en otra versión de Python, usa `python -m pip install -r requirements.txt`.

## Cómo jugar

Desde la carpeta del proyecto:

```bash
python main.py
```

1. Escribe el número de tu Pokémon (por ejemplo `25`) o su nombre (`pikachu`).
2. El rival aparece al azar y la batalla empieza sola.
3. Al final se muestra la imagen del ganador y puedes jugar otra vez (`s`) o salir (`n`).

## Estructura

```
├── main.py                 # Punto de entrada
├── pokebattle/
│   ├── api.py              # Consultas a la PokeAPI
│   ├── models.py           # Clase Pokemon
│   ├── battle.py           # Reglas de la batalla (sin consola)
│   ├── players.py          # Quién elige cada Pokémon (humano, aleatorio, IA a futuro)
│   ├── ui.py               # Todo lo que se ve en consola
│   └── game.py             # Bucle del juego
├── tests/                  # Pruebas con pytest
├── assets/demo.gif         # GIF de la demo
├── tools/demo/             # Scripts para volver a grabar el GIF
└── legacy/                 # Versiones anteriores, como historial
```

### Crear un rival nuevo

El rival es una clase que hereda de `Player` e implementa `choose_pokemon`. Recibe el Pokémon del jugador, así que un rival con IA puede elegir con esa información:

```python
from pokebattle.players import Player

class MiRival(Player):
    name = "Rival"
    def choose_pokemon(self, opponent=None):
        return "charizard"
```

## Pruebas

```bash
pip install pytest
python -m pytest
```

Las pruebas no necesitan internet.

## Volver a grabar el GIF

El GIF se graba con el juego real, pero con las respuestas de la PokeAPI simuladas (`tools/demo/sitecustomize.py`), para que siempre salgan los mismos Pokémon. Solo funciona en Linux o macOS (usa una pseudo-terminal):

```bash
pip install pyte
python tools/demo/record.py . /tmp/rec.json
python tools/demo/render.py /tmp/rec.json assets/demo.gif
```

## Historial de versiones

| Archivo | Qué hace |
|---|---|
| `legacy/consultaAPI.py` | Prueba inicial de consumo de API (tasas de cambio) |
| `legacy/consultaAPI_POK_move.py` | Consulta los movimientos y su poder |
| `legacy/consultaAPI_POK_V1.py` | Consulta un Pokémon y muestra sus stats e imagen |
| `legacy/consultaAPI_POK_V2-0.py` | Primera versión con batallas |
| `legacy/consultaAPI_POK_V2-1.py` | Ajustes a la batalla |
| `legacy/consultaAPI_POK_V2-2_Beta.py` | Última versión en un solo archivo |
| `pokebattle/` | **Versión actual**: código separado en módulos |
