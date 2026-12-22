#!/usr/bin/env python3
"""Elige R1 = R2 = R10 = R11, R3 = R5 y R12 con un modelo rápido de lazo cerrado (seleccion.c).

Se prueban dos linternas: 31,5 cd (medida en un celular) y 15 cd (una más débil). Regla:
(1) ninguna oscilación con R12 = 10 ohm; (2) como margen, tampoco con R12 = 8,2 ohm, salvo
el 1 % de las esquinas; (3) zona muerta de al menos 150 mV en toda la escala; (4) de las que
quedan, la de menor error máximo. La elegida se verifica con el circuito completo en
revalidar.py.
"""
from concurrent.futures import ThreadPoolExecutor
import csv
import itertools
from pathlib import Path
import subprocess
import tempfile

RAIZ = Path(__file__).resolve().parent
ESCENAS = [(.15, 20), (.15, 100), (.15, 300), (.2, 20), (.2, 100), (.2, 300), (.3, 20), (.3, 100)]   # m, lx
ESQUINAS = [(j, tf, v, 1, d, cd, amb, ldr) for j in (2e-4, 4e-4, 6e-4) for tf in (.0735, .097) for v in (8, 9.6)
            for d, amb in ESCENAS for cd in (15, 31.5) for ldr in (8, 20)]
R1, R3, R12 = (1.5, 1.8, 2.2, 2.7), (39, 47, 56), (8.2, 10)

with tempfile.TemporaryDirectory() as tmp:
    exe = str(Path(tmp) / "seleccion")
    subprocess.run(["cc", "-O3", "-o", exe, str(RAIZ / "seleccion.c"), "-lm"], check=True)

    def correr(a):
        salida = subprocess.run([exe, *map(str, a)], capture_output=True, text=True, check=True).stdout
        return [tuple(map(float, x.split())) for x in salida.split("|")[:4]]

    combos = list(itertools.product(R1, R3, R12))
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(correr, [(a, a, b, 620, c, *e) for a, b, c in combos for e in ESQUINAS]))
filas = []
for k, (a, b, c) in enumerate(combos):
    q = res[k * len(ESQUINAS):(k + 1) * len(ESQUINAS)]
    err = sorted(abs(x[0]) for y in q for x in y)
    filas.append({"R1_kohm": a, "R3_kohm": b, "R12_ohm": c, "zona_muerta_min_mV": round(2500 * b / (b + 620)),
                  "esquinas_con_oscilacion": sum(any(x[1] > 1 for x in y) for y in q), "esquinas": len(ESQUINAS),
                  "error_mediana_grados": err[len(err) // 2], "error_max_grados": err[-1]})
with (RAIZ / "resultados" / "seleccion.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, list(filas[0]), lineterminator="\n"); w.writeheader(); w.writerows(filas)
osc = {(f["R1_kohm"], f["R3_kohm"], f["R12_ohm"]): f["esquinas_con_oscilacion"] for f in filas}
validas = [f for f in filas if f["R12_ohm"] == 10 and f["esquinas_con_oscilacion"] == 0
           and osc[f["R1_kohm"], f["R3_kohm"], 8.2] <= .01 * len(ESQUINAS) and f["zona_muerta_min_mV"] >= 150]
validas.sort(key=lambda f: (f["error_max_grados"], f["error_mediana_grados"]))
for f in filas:
    print("ELEGIDA" if f is validas[0] else "       ", *(f"{k}={v}" for k, v in f.items()))
