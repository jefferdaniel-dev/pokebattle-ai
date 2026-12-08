"""Graba assets/demo.gif jugando el juego real: se abre la terminal, se lanza
el juego, se juegan dos batallas y se sale.

El juego corre en este mismo proceso con la PokeAPI simulada y un reloj
virtual, así que no usa internet, no espera de verdad y siempre salen los
mismos Pokémon. Funciona en Windows, Linux y macOS.

    pip install pyte
    python tools/demo/make_gif.py
"""
import sys
from pathlib import Path

import pyte
import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from pokebattle import game, ui  # noqa: E402  (ui inicia colorama al importarse)

OUT = ROOT / "assets" / "demo.gif"
PROMPT = "PS C:\\proyectos\\pokebattle-ai> "
# (respuesta que se escribe, segundos que se mira la pantalla antes de escribirla)
ANSWERS = [("128", 1.0), ("s", 2.5), ("150", 1.0), ("n", 2.5)]

# ---------- PokeAPI simulada (stats reales de la PokeAPI) ----------

def poke(pid, name, types, stats, efforts):
    names = ["hp", "attack", "defense", "special-attack", "special-defense", "speed"]
    return {"id": pid, "name": name, "types": [{"type": {"name": t}} for t in types],
            "stats": [{"stat": {"name": n}, "base_stat": v, "effort": efforts.get(n, 0)}
                      for n, v in zip(names, stats)]}


CHOSEN = {
    "128": poke(128, "tauros", ["normal"], [75, 100, 95, 40, 70, 110], {"attack": 1, "speed": 1}),
    "150": poke(150, "mewtwo", ["psychic"], [106, 110, 90, 154, 90, 130], {"special-attack": 3}),
}
RIVALS = [
    poke(59, "arcanine", ["fire"], [90, 110, 80, 100, 80, 95], {"attack": 2}),
    poke(130, "gyarados", ["water", "flying"], [95, 125, 79, 60, 100, 81], {"attack": 2}),
]


class FakeResponse:
    status_code = 200

    def __init__(self, data):
        self._data = data

    def json(self):
        return self._data

    def raise_for_status(self):
        pass


def fake_get(url, *args, **kwargs):
    ident = url.rstrip("/").rsplit("/", 1)[-1]
    return FakeResponse(CHOSEN[ident] if ident in CHOSEN else RIVALS.pop(0))

# ---------- Grabación con reloj virtual ----------

class Recorder:
    """Guarda lo que el juego escribe en pantalla junto al segundo en que lo escribe."""

    def __init__(self):
        self.t = 0.0
        self.events = []

    def write(self, text):
        if text:
            # Igual que colorama con autoreset: el color no pasa a la siguiente escritura
            if "\x1b[" in text:
                text += "\x1b[0m"
            self.events.append((self.t, text.replace("\n", "\r\n")))
        return len(text)

    def flush(self):
        pass

    def wait(self, seconds):
        self.t += seconds

    def type(self, text, per_char=0.11):
        for ch in text:
            self.write(ch)
            self.wait(per_char)
        self.wait(0.4)
        self.write("\n")


def record():
    rec = Recorder()
    answers = iter(ANSWERS)

    def ask(prompt):
        rec.write(prompt)
        answer, pause = next(answers)
        rec.wait(pause)
        rec.type(answer)
        return answer

    requests.get = fake_get
    ui.time.sleep = rec.wait
    ui.clear = lambda: rec.write("\x1b[2J\x1b[H")
    ui.show_image = lambda pokemon: None
    real_stdout, sys.stdout = sys.stdout, rec
    try:
        rec.wait(0.8)                      # ventana recién abierta
        rec.write(PROMPT)
        rec.wait(1.2)
        rec.type("python main.py")
        rec.wait(0.5)
        game.main(ask=ask)
        rec.write(PROMPT)
        rec.wait(3.5)                      # pantalla final antes de repetir
    finally:
        sys.stdout = real_stdout
    return rec

# ---------- Dibujo de los cuadros ----------

COLS, ROWS = 92, 32
FONT_CANDIDATES = [
    "C:/Windows/Fonts/consola.ttf",
    "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
]
FONT_SIZE = 16
BG, FG, BAR_BG = (40, 44, 52), (200, 204, 212), (28, 30, 36)
PALETTE = {
    "default": FG, "cyan": (86, 182, 194), "magenta": (198, 120, 221), "green": (152, 195, 121),
    "red": (224, 108, 117), "yellow": (229, 192, 123), "blue": (97, 175, 239), "white": (230, 232, 236),
}
PAD_X, PAD_Y, BAR_H = 16, 12, 38


def load_font():
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, FONT_SIZE)
    sys.exit("No encontré una fuente monoespaciada; agrega una ruta en FONT_CANDIDATES.")


FONT = load_font()
UI_FONT = ImageFont.truetype(FONT.path, 13)
CW = round(FONT.getlength("M"))
CH = round(FONT_SIZE * 1.35)
W, H = COLS * CW + 2 * PAD_X, ROWS * CH + 2 * PAD_Y + BAR_H


def window():
    """Ventana vacía al estilo de Windows Terminal, con su pestaña de PowerShell."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, BAR_H], fill=BAR_BG)
    d.rounded_rectangle([8, 7, 228, BAR_H + 8], radius=8, fill=BG)
    d.rounded_rectangle([20, 15, 36, 31], radius=3, fill=(1, 36, 86))
    d.text((23, 14), ">", font=UI_FONT, fill=(230, 232, 236))
    d.text((46, 13), "PowerShell", font=UI_FONT, fill=(230, 232, 236))
    d.text((208, 13), "×", font=UI_FONT, fill=(150, 156, 168))
    d.text((242, 13), "+", font=UI_FONT, fill=(150, 156, 168))
    mid = BAR_H // 2
    x = W - 128
    d.line([x, mid, x + 10, mid], fill=(200, 204, 212))                       # minimizar
    d.rectangle([x + 46, mid - 5, x + 56, mid + 5], outline=(200, 204, 212))  # maximizar
    d.line([x + 92, mid - 5, x + 102, mid + 5], fill=(200, 204, 212))         # cerrar
    d.line([x + 92, mid + 5, x + 102, mid - 5], fill=(200, 204, 212))
    return im


def frame(screen, cursor=True):
    im = window()
    d = ImageDraw.Draw(im)
    for y in range(ROWS):
        row = screen.buffer[y]
        top = BAR_H + PAD_Y + y * CH
        is_prompt = screen.display[y].startswith(PROMPT)
        for x in range(COLS):
            ch = row[x]
            if ch.data == " ":
                continue
            color = PALETTE["blue"] if is_prompt and x < len(PROMPT) - 1 else PALETTE.get(ch.fg, FG)
            if ch.data == "█":  # bloque lleno: se pinta como rectángulo para que no queden huecos
                d.rectangle([PAD_X + x * CW, top + 3, PAD_X + (x + 1) * CW - 1, top + CH - 3], fill=color)
            else:
                d.text((PAD_X + x * CW, top), ch.data, font=FONT, fill=color)
    if cursor:
        cx, cy = PAD_X + screen.cursor.x * CW, BAR_H + PAD_Y + screen.cursor.y * CH
        d.rectangle([cx, cy + 3, cx + CW - 1, cy + CH - 3], fill=(230, 232, 236))
    return im


def render(events, out):
    screen = pyte.Screen(COLS, ROWS)
    stream = pyte.Stream(screen)
    frames, durations = [], []

    def add(im, ms):
        frames.append(im)
        durations.append(max(20, int(ms)))

    first_t = events[0][0]
    add(window(), first_t * 1000)          # la terminal se abre vacía
    for i, (t, text) in enumerate(events):
        stream.feed(text)
        gap = (events[i + 1][0] if i + 1 < len(events) else t + 3.5) - t
        if gap < 0.05:
            continue
        if gap > 0.9 and screen.display[screen.cursor.y].strip():  # esperando: el cursor parpadea
            n = max(2, int(gap / 0.5))
            for k in range(n):
                add(frame(screen, cursor=k % 2 == 0), gap * 1000 / n)
        else:
            add(frame(screen), gap * 1000)

    # Paleta común para todos los cuadros (incluye todos los colores del juego)
    sample = Image.new("RGB", (W, H * 4 + 20))
    for k, idx in enumerate(range(0, len(frames), max(1, len(frames) // 4))):
        if k < 4:
            sample.paste(frames[idx], (0, k * H))
    swatch = ImageDraw.Draw(sample)
    for k, color in enumerate(PALETTE.values()):
        swatch.rectangle([k * 20, H * 4, k * 20 + 19, H * 4 + 19], fill=color)
    palette = sample.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    quantized = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    quantized[0].save(out, save_all=True, append_images=quantized[1:], duration=durations,
                      loop=0, optimize=True)
    print(f"{out.relative_to(ROOT)}: {len(frames)} cuadros, {sum(durations) / 1000:.1f} s, {W}x{H}")


if __name__ == "__main__":
    render(record().events, OUT)
