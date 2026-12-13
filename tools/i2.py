"""Leitura/escrita da tabela I2 Localization (I2Languages) do Toads of the Bayou."""
import os
import struct

import UnityPy

GAME = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(GAME, "Toads of the Bayou_Data")
ASSET = os.path.join(DATA, "resources.assets")
BACKUP = os.path.join(GAME, "PTBR", "backup", "resources.assets")
LANGS = ["English", "French", "Simplified Chinese", "German", "Spanish",
         "Corrections", "Achievement Description", "Localisation note"]


class Reader:
    def __init__(self, data, pos=0):
        self.d, self.p = data, pos

    def i32(self):
        v = struct.unpack_from("<i", self.d, self.p)[0]
        self.p += 4
        return v

    def raw(self, n):
        v = self.d[self.p:self.p + n]
        self.p = (self.p + n + 3) & ~3
        return v

    def s(self):
        return self.raw(self.i32()).decode("utf-8")


def _pack_bytes(b):
    return struct.pack("<i", len(b)) + b + b"\0" * (-len(b) % 4)


def _pack_str(s):
    return _pack_bytes(s.encode("utf-8"))


def find_object(env):
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        if raw[28:28 + 4 + 11] == struct.pack("<i", 11) + b"I2Languages":
            return obj
    raise SystemExit("I2Languages nao encontrado")


def parse(raw):
    """Devolve (prefixo, termos, sufixo). Cada termo: dict(term, type, langs, flags, touch)."""
    r = Reader(raw, 28)
    r.s()          # m_Name
    r.p += 12      # flags do LanguageSourceData
    prefix = raw[:r.p]
    terms = []
    for _ in range(r.i32()):
        t = {"term": r.s(), "type": r.i32()}
        t["langs"] = [r.s() for _ in range(r.i32())]
        t["flags"] = bytes(r.raw(r.i32()))
        t["touch"] = [r.s() for _ in range(r.i32())]
        terms.append(t)
    return prefix, terms, raw[r.p:]


def build(prefix, terms, suffix):
    out = [bytes(prefix), struct.pack("<i", len(terms))]
    for t in terms:
        out.append(_pack_str(t["term"]))
        out.append(struct.pack("<i", t["type"]))
        out.append(struct.pack("<i", len(t["langs"])))
        out.extend(_pack_str(x) for x in t["langs"])
        out.append(_pack_bytes(t["flags"]))
        out.append(struct.pack("<i", len(t["touch"])))
        out.extend(_pack_str(x) for x in t["touch"])
    out.append(bytes(suffix))
    return b"".join(out)


def load(path=ASSET):
    env = UnityPy.load(path)
    obj = find_object(env)
    return env, obj, obj.get_raw_data()
