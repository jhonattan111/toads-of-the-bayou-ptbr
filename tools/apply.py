"""Aplica a traducao PT-BR (PTBR/pt/*.tsv) no lugar do espanhol em resources.assets.

Sempre parte do backup original. Se o backup nao existir (ex.: depois de um
update do jogo voce apagou a pasta backup), ele e recriado a partir do arquivo atual.
Uso: python apply.py [--check]   (--check so valida, nao grava)
"""
import collections
import glob
import os
import re
import shutil
import sys

import i2

sys.stdout.reconfigure(encoding="utf-8")
CHECK = "--check" in sys.argv
SLOT = i2.LANGS.index("Spanish")
OLD_NAME, NEW_NAME, NEW_CODE = "Spanish", "Português", "pt-BR"
SCENES = ["level0", "level1"]  # cenas com o seletor de idioma (LanguageSettings)
TAG = re.compile(r"<[^<>]+>")


def unesc(s):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "\\": "\\"}[m.group(1)], s)


if not os.path.exists(i2.BACKUP):
    os.makedirs(os.path.dirname(i2.BACKUP), exist_ok=True)
    shutil.copy2(i2.ASSET, i2.BACKUP)
    print("backup criado a partir do arquivo atual")

env, obj, raw = i2.load(i2.BACKUP)
prefix, terms, suffix = i2.parse(raw)

pt = {}
for path in sorted(glob.glob(os.path.join(i2.GAME, "PTBR", "pt", "*.tsv"))):
    for n, line in enumerate(open(path, encoding="utf-8").read().replace("\r", "").split("\n"), 1):
        if not line:
            continue
        idx, _, text = line.partition("\t")
        assert idx.isdigit() and text, f"{path}:{n} linha invalida"
        pt[int(idx)] = unesc(text)

problems = []
edge = lambda s: (s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):])
for i, t in enumerate(terms):
    en, es = t["langs"][0], t["langs"][SLOT]
    if not es:
        if i in pt:
            problems.append(f"{i} {t['term']}: traducao para termo sem texto")
        continue
    if i not in pt:
        problems.append(f"{i} {t['term']}: SEM TRADUCAO")
        continue
    ref = en or es
    if en:  # editores removem espacos finais: copia os espacos das pontas do original
        pt[i] = edge(en)[0] + pt[i].strip() + edge(en)[1]
    a =collections.Counter(TAG.findall(ref))
    b = collections.Counter(TAG.findall(pt[i]))
    if en and a != b:
        problems.append(f"{i} {t['term']}: tags diferentes {dict(a - b)} / {dict(b - a)}")
    if en and edge(en) != edge(pt[i]):
        problems.append(f"{i} {t['term']}: espacos nas pontas diferentes")
    if en and en.count("\n") != pt[i].count("\n"):
        problems.append(f"{i} {t['term']}: quebras de linha {en.count(chr(10))} vs {pt[i].count(chr(10))}")
extra = [i for i in pt if i >= len(terms)]
if extra:
    problems.append(f"indices inexistentes: {extra}")

print(len(pt), "traducoes;", len(problems), "problemas")
for p in problems:
    print("  -", p)
if problems or CHECK:
    sys.exit(1 if problems else 0)

for i, text in pt.items():
    terms[i]["langs"][SLOT] = text
# Renomeia o idioma (o menu mostra o nome do idioma do I2).
old_lang = i2._pack_str(OLD_NAME) + i2._pack_str("es")
assert bytes(suffix).count(old_lang) == 1, "idioma Spanish/es nao encontrado"
suffix = bytes(suffix).replace(old_lang, i2._pack_str(NEW_NAME) + i2._pack_str(NEW_CODE))
obj.set_raw_data(i2.build(prefix, terms, suffix))
data = env.file.save()

# Releitura de verificacao antes de substituir o arquivo do jogo.
env2 = i2.UnityPy.load(data)
raw2 = i2.find_object(env2).get_raw_data()
_, terms2, suffix2 = i2.parse(raw2)
assert bytes(suffix2) == suffix and len(terms2) == len(terms)
assert all(terms2[i]["langs"][SLOT] == v for i, v in pt.items())
assert all(a["langs"][0] == b["langs"][0] for a, b in zip(terms, terms2))
n1 = len(list(i2.UnityPy.load(i2.BACKUP).objects))
assert n1 == len(list(env2.objects)), "numero de objetos mudou"
with open(i2.ASSET, "wb") as f:
    f.write(data)
print("OK: gravado", i2.ASSET, f"({len(data)} bytes, {n1} objetos)")

# O seletor de idioma (classe LanguageSettings) guarda a lista de nomes nas cenas.
for scene in SCENES:
    src = os.path.join(os.path.dirname(i2.BACKUP), scene)
    dst = os.path.join(i2.DATA, scene)
    if not os.path.exists(src):
        shutil.copy2(dst, src)
    senv = i2.UnityPy.load(src)
    hits = 0
    for o in senv.objects:
        if o.type.name != "MonoBehaviour":
            continue
        r = bytes(o.get_raw_data())
        if i2._pack_str(OLD_NAME) not in r:
            continue
        assert len(r) < 200, f"{scene}: 'Spanish' em objeto inesperado ({len(r)} bytes)"
        assert r.count(i2._pack_str(OLD_NAME)) == 1
        o.set_raw_data(r.replace(i2._pack_str(OLD_NAME), i2._pack_str(NEW_NAME)))
        hits += 1
    assert hits == 1, f"{scene}: esperava 1 LanguageSettings, achei {hits}"
    sdata = senv.file.save()
    a = {o.path_id: bytes(o.get_raw_data()) for o in i2.UnityPy.load(src).objects}
    b = {o.path_id: bytes(o.get_raw_data()) for o in i2.UnityPy.load(sdata).objects}
    assert a.keys() == b.keys() and sum(a[k] != b[k] for k in a) == 1
    with open(dst, "wb") as f:
        f.write(sdata)
    print("OK: gravado", dst, f"({len(sdata)} bytes)")
