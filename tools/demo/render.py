import json, sys, pyte
from PIL import Image, ImageDraw, ImageFont
ev = json.load(open(sys.argv[1])); out = sys.argv[2]
COLS, ROWS = 96, 30
F = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
FB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
font = ImageFont.truetype(F, 15); fontb = ImageFont.truetype(FB, 15)
tfont = ImageFont.truetype(F, 14)
CW = round(font.getlength("M")); CH = 21
PADX, PADY, BAR = 14, 10, 30
W, H = COLS * CW + 2 * PADX, ROWS * CH + 2 * PADY + BAR
BG, FG, BARC = (40, 44, 52), (171, 178, 191), (33, 37, 43)
PAL = {"default": FG, "cyan": (86, 182, 194), "magenta": (198, 120, 221), "green": (152, 195, 121),
       "red": (224, 108, 117), "yellow": (229, 192, 123), "blue": (97, 175, 239), "white": (220, 223, 228),
       "brightcyan": (86, 182, 194), "brightmagenta": (198, 120, 221), "brightgreen": (152, 195, 121), "brightred": (224, 108, 117)}
PROMPT = "PS C:\\proyectos\\pokebattle-ai>"
TITLE = "Terminal  ·  pokebattle-ai"

def chrome(d):
    d.rectangle([0, 0, W, BAR], fill=BARC)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        x = 18 + i * 20; d.ellipse([x - 6, BAR // 2 - 6, x + 6, BAR // 2 + 6], fill=c)
    tw = tfont.getlength(TITLE); d.text(((W - tw) / 2, 7), TITLE, font=tfont, fill=(150, 156, 168))

def frame(screen, cursor=True):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); chrome(d)
    for y in range(ROWS):
        line = screen.buffer[y]; py = BAR + PADY + y * CH
        rowtext = "".join(line[x].data for x in range(COLS))
        for x in range(COLS):
            ch = line[x]
            if ch.data == " ": continue
            col = PAL.get(ch.fg, FG)
            if rowtext.startswith(PROMPT) and x < len(PROMPT): col = PAL["blue"]
            d.text((PADX + x * CW, py), ch.data, font=fontb if ch.bold else font, fill=col)
    if cursor and not screen.cursor.hidden:
        cx, cy = PADX + screen.cursor.x * CW, BAR + PADY + screen.cursor.y * CH
        d.rectangle([cx, cy + 2, cx + CW - 1, cy + CH - 2], fill=(220, 223, 228))
    return im

frames, durs = [], []
def add(im, ms):
    if frames and ms < 20: durs[-1] += ms; frames[-1] = im; return
    frames.append(im); durs.append(int(ms))

s = pyte.Screen(COLS, ROWS); st = pyte.Stream(s)
# Apertura de la terminal: ventana vacía y luego el prompt parpadeando
blank = Image.new("RGB", (W, H), BG); chrome(ImageDraw.Draw(blank))
add(blank, 700)
times = [t for t, _ in ev] + [ev[-1][0] + 4.0]
for i, (t, data) in enumerate(ev):
    st.feed(data)
    gap = times[i + 1] - t
    if gap < 0.05: continue
    gap = min(gap, 2.6 if i < len(ev) - 1 else 4.0)
    if gap > 0.9 and s.display[s.cursor.y].startswith(PROMPT):  # parpadeo del cursor en el prompt
        n = int(gap / 0.45)
        for k in range(n): add(frame(s, cursor=(k % 2 == 0)), gap * 1000 / n)
    else:
        add(frame(s), gap * 1000)
print(len(frames), sum(durs) / 1000, "s", W, H)
m = Image.new("RGB", (W, H * 3)); m.paste(frames[0], (0, 0)); m.paste(frames[len(frames)//2], (0, H)); m.paste(frames[-1], (0, 2 * H))
ImageDraw.Draw(m).rectangle([0, 0, 40, 40], fill=PAL["red"])
pal = m.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
q[0].save(out, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True, disposal=1)
