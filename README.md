# POK API Automation

Juego de batallas Pokémon por consola en Python. Eliges tu Pokémon por su número, el rival se elige al azar desde la [PokeAPI](https://pokeapi.co/) y la batalla se juega por turnos según las estadísticas de cada uno (ataque, defensa, velocidad y HP).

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

```bash
cd src
python consultaAPI_POK_V2-2_Beta.py
```

1. Escribe el número de tu Pokémon (por ejemplo `25` para Pikachu, entre 1 y 898).
2. El rival aparece al azar y la batalla empieza sola.
3. Al final se muestra la imagen del ganador y puedes jugar otra vez (`s`) o salir (`n`).

## Estructura

```
POK-api-automation/
├── src/                    # Versión actual del juego
│   └── consultaAPI_POK_V2-2_Beta.py
├── legacy/                 # Versiones anteriores, solo como historial
├── tests/                  # Tests automatizados (futuro)
├── requirements.txt        # Dependencias
└── README.md
```

## Historial de versiones

| Archivo | Qué hace |
|---|---|
| `legacy/consultaAPI.py` | Prueba inicial de consumo de API (tasas de cambio) |
| `legacy/consultaAPI_POK_move.py` | Consulta los movimientos y su poder |
| `legacy/consultaAPI_POK_V1.py` | Consulta un Pokémon y muestra sus stats e imagen |
| `legacy/consultaAPI_POK_V2-0.py` | Primera versión con batallas |
| `legacy/consultaAPI_POK_V2-1.py` | Ajustes a la batalla |
| `src/consultaAPI_POK_V2-2_Beta.py` | **Versión actual**: rival aleatorio |
