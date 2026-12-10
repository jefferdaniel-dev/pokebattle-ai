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
  y elige tus ataques turno a turno: el tipo de cada uno puede cambiar la batalla.
</p>

---

## 🎮 Así se juega

<p align="center">
  <img src="assets/demo.gif" alt="Demo: se abre PowerShell y se lanza el juego con python main.py. En la batalla rápida, Charizard le gana a Venusaur con Lanzallamas y se abre su imagen. Luego se empieza una aventura con Charmander de nivel 5, que le gana a Bulbasaur y recibe experiencia. Al final se guarda la partida y se sale" width="760">
</p>

1. Abre una terminal en la carpeta del proyecto y escribe `python main.py`.
2. Elige un modo: **batalla rápida**, **aventura** o **continuar** tu partida.
3. Escribe el número de tu Pokémon (por ejemplo `25`) o su nombre (`pikachu`).
4. El rival aparece al azar. En cada turno escribe el número del ataque que quieres usar.
5. Al final responde `s` para otra batalla o `n` para volver al menú.

## ✨ Qué tiene

| | |
|---|---|
| 🔢 **Más de 800 Pokémon** | Cualquiera de la PokeAPI, por número o por nombre. |
| 🎲 **Rival sorpresa** | La máquina elige un Pokémon al azar en cada batalla. |
| 🔥 **4 ataques por Pokémon** | Con su tipo, poder y precisión, y nombres en español. |
| 🎯 **Ventajas de tipo** | Agua contra fuego es muy eficaz; eléctrico contra tierra no hace nada. |
| 🌱 **Modo aventura** | Tu Pokémon gana experiencia, sube de nivel, aprende ataques y evoluciona. |
| 💾 **Partida guardada** | Se guarda sola después de cada victoria y la continúas cuando quieras. |
| ⚡ **El más rápido ataca primero** | Si empatan en velocidad, decide la suerte. |
| ❤️ **Barras de HP en color** | Tu Pokémon en cian, el rival en magenta. |
| 🖼️ **Imagen del ganador** | Se abre el arte oficial al terminar una batalla rápida y al evolucionar. |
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

- En la batalla rápida los dos pelean a **nivel 50**. En la aventura, al nivel de cada uno. Las stats dependen del nivel.
- Cada uno lleva hasta **4 ataques** que ya aprendió a ese nivel: el mejor de cada tipo y, si faltan, los siguientes.
- En cada ronda los dos eligen ataque y golpea primero el de más **velocidad**. Gana quien deje al otro en 0 de HP.
- Un ataque puede **fallar** según su precisión.
- Si ningún ataque le hace daño al rival, se usa **Forcejeo**.
- El daño de cada golpe es:

  ```
  daño = ((2 × nivel / 5 + 2) × poder × ataque / defensa / 50 + 2) × tipo propio × efectividad
  ```

  - **Ataque y defensa** son los físicos o los especiales, según el ataque.
  - **Tipo propio** es 1.5 si el ataque es del mismo tipo que quien lo usa.
  - **Efectividad** es 2, 1, 0.5 o 0 por cada tipo del rival: fuego contra planta hace el doble.

Para ver los ataques de un Pokémon y su daño contra otro sin jugar:

```bash
python tools/ver_ataques.py charizard 50 --contra venusaur
```

## 🌱 Modo aventura

- Empiezas con el Pokémon que quieras, del 1 al 898, a **nivel 5**.
- Los rivales tienen tu nivel o hasta dos menos, y una fuerza parecida a la tuya.
- Al ganar recibes **experiencia**: `experiencia base del rival × su nivel / 7`. Si pierdes, no pierdes nada.
- Al subir de nivel puedes **aprender ataques**. Si ya tienes 4, eliges cuál olvidar.
- **Evoluciona** al llegar al nivel de su especie: Charmander al 16 y Charmeleon al 36. Las evoluciones por piedra, intercambio o amistad todavía no están.
- La partida se guarda en `saves/partida.json`. Hay una sola; empezar otra pide confirmación antes de reemplazarla.

## 🧩 Estructura

```
├── main.py                 # Punto de entrada
├── pokebattle/
│   ├── api.py              # Consultas a la PokeAPI
│   ├── models.py           # Clases Pokemon, Move y Species
│   ├── moves.py            # Elige los 4 ataques de un Pokémon
│   ├── type_chart.py       # Tabla de efectividad entre tipos
│   ├── battle.py           # Reglas de la batalla (sin consola)
│   ├── players.py          # Quién elige Pokémon y ataques (humano, aleatorio, IA a futuro)
│   ├── ui.py               # Todo lo que se ve en consola
│   ├── match.py            # Una batalla completa en pantalla
│   ├── progress.py         # Experiencia, niveles y evolución (sin consola)
│   ├── storage.py          # Guarda y lee la partida en JSON
│   ├── adventure.py        # Modo aventura
│   └── game.py             # Menú principal y batalla rápida
├── tests/                  # Pruebas con pytest
├── assets/                 # Banner y GIF del README
├── tools/demo/make_gif.py  # Vuelve a grabar el GIF
├── tools/ver_ataques.py    # Muestra los ataques de un Pokémon según su nivel y su daño contra un rival
└── legacy/                 # Versiones anteriores, como historial
```

## 🤖 Crea tu propio rival

El rival es una clase que hereda de `Player`. `choose_pokemon` recibe el Pokémon del jugador, y `choose_move` los ataques disponibles y los dos Pokémon, así que un rival con IA puede decidir con esa información. Si no defines `choose_move`, ataca al azar:

```python
from pokebattle.players import Player

class MiRival(Player):
    name = "Rival"
    def choose_pokemon(self, opponent=None):
        return "charizard"

    def choose_move(self, moves, me, opponent):
        return max(moves, key=lambda move: move.power)
```

> **Siguiente objetivo:** que el rival sea un agente con IA (por ejemplo con LangGraph).

## 🧪 Pruebas

```bash
pip install pytest
python -m pytest
```

Las pruebas no necesitan internet.

## 🎬 Volver a grabar el GIF

El GIF se graba jugando el juego real con un reloj virtual, un rival fijo y la misma suerte: siempre sale la misma partida y tarda unos segundos. Necesita internet. Funciona en Windows, Linux y macOS.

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
