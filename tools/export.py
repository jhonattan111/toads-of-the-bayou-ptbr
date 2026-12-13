"""Exporta os textos originais (do backup) para PTBR/source.json e checa as fontes."""
import json
import os
import struct
import sys

import i2

sys.stdout.reconfigure(encoding="utf-8")
env, obj, raw = i2.load(i2.BACKUP)
prefix, terms, suffix = i2.parse(raw)
assert i2.build(prefix, terms, suffix) == bytes(raw), "round-trip falhou"
print("round-trip OK;", len(terms), "termos")

out = [{"term": t["term"], **{l: v for l, v in zip(i2.LANGS, t["langs"]) if v}} for t in terms]
dst = os.path.join(i2.GAME, "PTBR", "source.json")
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("gravado", dst)

# Fontes TMP: procura entradas da tabela de caracteres (tipo=1, unicode) no dado bruto.
need = "ãõâêôçáéíóúàÃÕÂÊÔÇÁÉÍÓÚÀ"
for name in sorted(os.listdir(i2.DATA)):
    if not (name.endswith(".assets") or name.startswith("level") or name == "globalgamemanagers"):
        continue
    e = i2.UnityPy.load(os.path.join(i2.DATA, name))
    for o in e.objects:
        if o.type.name != "MonoBehaviour":
            continue
        r = bytes(o.get_raw_data())
        has = lambda c: struct.pack("<iI", 1, ord(c)) in r
        if has("A") and has("e") and has("z"):
            n = struct.unpack_from("<i", r, 28)[0]
            nm = r[32:32 + n].decode("utf-8", "replace") if 0 < n < 100 else "?"
            missing = "".join(c for c in need if not has(c))
            print(f"FONTE {name}: {nm!r} faltando: {missing or 'nada'}")
