# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Juego de batallas Pokémon por consola en Python (3.8+). El jugador elige su Pokémon, el rival sale de la PokeAPI y pelean por turnos según sus stats. Objetivo siguiente del proyecto: un rival con IA (p. ej. LangGraph). El código, los comentarios y los mensajes al usuario están en español.

## Comandos

```bash
pip install -r requirements.txt   # requests, Pillow, colorama
python main.py                    # o: python -m pokebattle
pip install pytest
python -m pytest                              # todas las pruebas (no usan internet)
python -m pytest tests/test_battle.py::test_on_turn_callback   # una sola prueba
```

No hay linter ni build configurados. Si cambia lo que se ve en consola, vuelve a grabar `assets/demo.gif` con `pip install pyte` y `python tools/demo/make_gif.py`: juega el juego real en el mismo proceso con un reloj virtual, rival fijo y `rng` con semilla (necesita internet). Las respuestas están escritas en `ANSWERS`, así que hay que revisarlo si cambian `ui.clear`, `ui.time.sleep`, `ui.show_image` o la firma de `game.main`.

## Arquitectura

El paquete `pokebattle/` separa responsabilidades para que la lógica se pruebe sin consola ni red:

- `models.Pokemon` es un dataclass. `stats` guarda las stats base; las reales salen de `stat_at_level` según `level`. `hp` es estado mutable de la batalla y se inicializa a `max_hp` al crear el objeto, así que el nivel se pasa al crearlo (`api.get_pokemon(id, level)`), no después. La batalla rápida pide el Pokémon otra vez en cada batalla; la aventura conserva el objeto y llama a `heal()`.
- `api.py` es el único módulo que llama a la PokeAPI (`get_pokemon` lanza `PokemonNotFound` en 404; `get_sprite_bytes` devuelve `None` si falla). `MAX_POKEMON_ID` limita el rango del rival aleatorio.
- `moves.py` elige hasta 4 ataques (`choose_moves`) entre los que `api.get_known_moves` trae según `pokemon.level`; los niveles salen de un solo juego por Pokémon (`api.VERSION_GROUPS`). `match.load` los deja en `pokemon.moves`. `type_chart.py` es la tabla de efectividad, copiada de la PokeAPI. Para ver ataques y daño sin jugar: `python tools/ver_ataques.py charizard 50 --contra venusaur`.
- `battle.py` es lógica pura: `run_battle` es un bucle (no recursivo, a propósito) por rondas. Los dos lados eligen ataque con su `choose_move` sin ver el del otro, y golpea primero el más rápido. `available_moves` ofrece solo `STRUGGLE` si ningún ataque afecta al rival, para que la batalla pueda terminar. Acepta un `rng` inyectable para pruebas deterministas y un callback `on_turn` que la UI usa para redibujar.
- `players.py`: un jugador es una subclase de `Player` que implementa `choose_pokemon(opponent)`, que devuelve un número o nombre, y opcionalmente `choose_move(moves, me, opponent)`, que devuelve uno de `moves` (al azar por defecto). El rival recibe el Pokémon ya cargado del humano como `opponent`; este es el punto de extensión para un rival con IA, sin tocar la batalla.
- `ui.py` concentra todo lo que imprime, limpia pantalla (`os.system`), duerme (`TURN_DELAY`) o abre imágenes (Pillow).
- `match.py` (`load` y `fight`) es una batalla completa en pantalla, común a todos los modos.
- `progress.py` son las reglas puras de experiencia, niveles y evolución. Las tablas y evoluciones vienen de `api.get_species`, que solo considera las evoluciones por nivel y descarta las formas regionales.
- `storage.py` guarda una sola partida en `saves/partida.json` (fuera de git) de forma atómica. Solo guarda lo que no se puede volver a pedir a la API. Si cambia el formato, sube `VERSION` y migra las partidas anteriores.
- `adventure.py` une esas piezas. `reward` guarda la experiencia antes de consultar la red, para no perderla si falla.
- `game.py` es el menú principal y la batalla rápida; `main(human, rival, ask)` acepta jugadores y la función de entrada inyectados, que es como `tests/test_game.py` juega partidas completas.

Al probar, se parchean `get_pokemon` y las demás funciones de `api` en el módulo que las usa (`match`, `adventure`), o `requests`. En `tests/conftest.py`, `make_pokemon` crea Pokémon con stats a medida, `quiet_ui` quita esperas e imágenes, y `save_path` se aplica siempre para que ninguna prueba toque la partida real.

`legacy/` guarda las versiones anteriores en un solo archivo como historial: no se importa ni se modifica.
