<p align="center">
  <img src="assets/banner.png" alt="PokeBattle AI: una pokébola junto al título y el lema «Batallas Pokémon por turnos en tu terminal»" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8 o más nuevo">
  <img src="https://img.shields.io/badge/datos-PokeAPI-EF5350" alt="Datos de la PokeAPI">
  <img src="https://img.shields.io/badge/pruebas-pytest-0A9EDC?logo=pytest&logoColor=white" alt="Pruebas con pytest">
  <img src="https://img.shields.io/badge/licencia-MIT-FFCB05" alt="Licencia MIT">
</p>

<p align="center">
  Elige tu Pokémon por número o nombre, enfrenta a un rival sorpresa traído de la <a href="https://pokeapi.co/">PokeAPI</a><br>
  y mira cómo pelean turno a turno según su ataque, defensa, velocidad y HP.
</p>

---

## 🎮 Así se juega

<p align="center">
  <img src="assets/demo.gif" alt="Demo: se abre PowerShell, se lanza el juego con python main.py, se juega una batalla con Tauros contra Arcanine y se abre la imagen de Tauros ganador, se responde s para otra, se juega con Mewtwo contra Gyarados, se abre la imagen de Mewtwo y se responde n para salir" width="760">
</p>

1. Abre una terminal en la carpeta del proyecto y escribe `python main.py`.
2. Escribe el número de tu Pokémon (por ejemplo `25`) o su nombre (`pikachu`).
3. El rival aparece al azar y la batalla empieza sola: las barras de HP bajan con cada golpe.
4. Al final se abre la imagen del ganador. Responde `s` para otra batalla o `n` para salir.

## ✨ Qué tiene

| | |
|---|---|
| 🔢 **Más de 800 Pokémon** | Cualquiera de la PokeAPI, por número o por nombre. |
| 🎲 **Rival sorpresa** | La máquina elige un Pokémon al azar en cada batalla. |
| ⚡ **El más rápido ataca primero** | Si empatan en velocidad, decide la suerte. |
| ❤️ **Barras de HP en color** | Tu Pokémon en cian, el rival en magenta. |
| 🖼️ **Imagen del ganador** | Se abre el arte oficial del Pokémon que gana. |
| 🤖 **Listo para un rival con IA** | El rival es una clase intercambiable que ve tu Pokémon antes de elegir. |

## 🚀 Inicio rápido

Necesitas Python 3.8 o más nuevo y conexión a internet.

```bash
git clone https://github.com/jefferdaniel-dev/pokebattle-ai.git
cd pokebattle-ai
pip install -r requirements.txt
python main.py
```

Si `pip` instala en otra versión de Python, usa `python -m pip install -r requirements.txt`.

## ⚔️ Reglas de la batalla

- Ataca primero el Pokémon con más **velocidad**.
- Los turnos se alternan hasta que uno llega a 0 de HP.
- El daño de cada golpe usa la fórmula simplificada de los juegos, con nivel 50 y poder 20:

  ```
  daño = ((2 × 50 / 5 + 2) × 20 × ataque / defensa) / 50 + 2
  ```

## 🧩 Estructura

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
├── assets/                 # Banner y GIF del README
├── tools/demo/make_gif.py  # Vuelve a grabar el GIF
└── legacy/                 # Versiones anteriores, como historial
```

## 🤖 Crea tu propio rival

El rival es una clase que hereda de `Player` e implementa `choose_pokemon`. Recibe el Pokémon del jugador, así que un rival con IA puede elegir con esa información:

```python
from pokebattle.players import Player

class MiRival(Player):
    name = "Rival"
    def choose_pokemon(self, opponent=None):
        return "charizard"
```

> **Siguiente objetivo:** que el rival sea un agente con IA (por ejemplo con LangGraph).

## 🧪 Pruebas

```bash
pip install pytest
python -m pytest
```

Las pruebas no necesitan internet.

## 🎬 Volver a grabar el GIF

El GIF se graba jugando el juego real con la PokeAPI simulada y un reloj virtual: siempre salen los mismos Pokémon y tarda unos segundos. Solo usa internet para descargar la imagen de cada ganador. Funciona en Windows, Linux y macOS.

```bash
pip install pyte
python tools/demo/make_gif.py
```

<details>
<summary><b>📜 Historial de versiones</b></summary>

| Archivo | Qué hace |
|---|---|
| `legacy/consultaAPI.py` | Prueba inicial de consumo de API (tasas de cambio) |
| `legacy/consultaAPI_POK_move.py` | Consulta los movimientos y su poder |
| `legacy/consultaAPI_POK_V1.py` | Consulta un Pokémon y muestra sus stats e imagen |
| `legacy/consultaAPI_POK_V2-0.py` | Primera versión con batallas |
| `legacy/consultaAPI_POK_V2-1.py` | Ajustes a la batalla |
| `legacy/consultaAPI_POK_V2-2_Beta.py` | Última versión en un solo archivo |
| `pokebattle/` | **Versión actual**: código separado en módulos |

</details>

## 📄 Licencia

[MIT](LICENSE). Proyecto personal de aprendizaje, sin relación con Nintendo, Game Freak ni The Pokémon Company. Los datos y las imágenes vienen de la [PokeAPI](https://pokeapi.co/).
