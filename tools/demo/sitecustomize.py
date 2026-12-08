# Mock de la PokeAPI para grabar la demo sin red (datos reales de la PokeAPI).
import requests

def poke(pid, name, types, hp, atk, df, spa, spd, spe, eff):
    names = ["hp","attack","defense","special-attack","special-defense","speed"]
    vals = [hp, atk, df, spa, spd, spe]
    return {"id": pid, "name": name, "types": [{"type": {"name": t}} for t in types],
            "stats": [{"stat": {"name": n}, "base_stat": v, "effort": eff.get(n, 0)} for n, v in zip(names, vals)]}

DATA = {
    "128": poke(128, "tauros", ["normal"], 75, 100, 95, 40, 70, 110, {"attack": 1, "speed": 1}),
    "150": poke(150, "mewtwo", ["psychic"], 106, 110, 90, 154, 90, 130, {"special-attack": 3}),
}
RIVALS = [
    poke(59, "arcanine", ["fire"], 90, 110, 80, 100, 80, 95, {"attack": 2}),
    poke(130, "gyarados", ["water", "flying"], 95, 125, 79, 60, 100, 81, {"attack": 2}),
]

class R:
    def __init__(self, data, code=200): self._d, self.status_code, self.content = data, code, b""
    def json(self): return self._d
    def raise_for_status(self):
        if self.status_code >= 400: raise requests.HTTPError(self.status_code)

def fake_get(url, *a, **k):
    if "sprites" in url: return R(None, 404)
    ident = url.rstrip("/").rsplit("/", 1)[-1]
    if ident in DATA: return R(DATA[ident])
    return R(RIVALS.pop(0) if RIVALS else RIVALS_BACKUP)

RIVALS_BACKUP = RIVALS[-1]
requests.get = fake_get
