#!/usr/bin/env python3
"""Valida en ngspice el circuito simplificado de la revisión 4.0.

Pruebas: seguimiento con finales de carrera, zona muerta, modo común del LM393,
alimentación con batería de 9 V y adaptador, bloqueo del motor y polaridad invertida.
Ejecute desde esta carpeta:  python3 revalidar.py
"""

import csv
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

RAIZ = Path(__file__).resolve().parent

# Mismos instantes y eventos de la revisión 3.2. Cambian los tres casos con un
# KY-032 desconectado: en la rev 4.0 un sensor desconectado deja de bloquear.
SEGUIMIENTO = [
    (0.120, "LDR superior más iluminada", 1),
    (0.220, "KY_DN detecta obstáculo", 0),
    (0.252, "KY_DN vuelve a liberar A", 1),
    (0.300, "KY_DN desconectado: no bloquea", 1),
    (0.480, "LDR iguales tras giro A", 0),
    (0.650, "Giro B con KY_DN todavía activo", -1),
    (0.795, "KY_UP detecta obstáculo", 0),
    (0.860, "KY_UP vuelve a liberar B", -1),
    (0.990, "LDR iguales tras giro B", 0),
    (1.180, "LDR inferior más iluminada", -1),
    (1.265, "KY_UP detecta obstáculo nuevamente", 0),
    (1.345, "KY_UP desconectado: no bloquea", -1),
    (1.425, "KY_DN activo y KY_UP desconectado", -1),
    (1.620, "Giro A con KY_UP todavía activo", 1),
]

# Tolerancias del 1 % en la red de resistencias y ±9 mV de offset (LM393: 9 mV máx. a 25 °C).
AJUSTES = {
    "nominal": "",
    "desajuste_1": ".param r1v=99k r2v=101k r3v=21.78k r4v=626.2k r5v=22.22k r6v=613.8k "
                  "r10v=81.18k r11v=82.82k vos_up=-9m vos_dn=9m",
    "desajuste_2": ".param r1v=101k r2v=99k r3v=22.22k r4v=613.8k r5v=21.78k r6v=626.2k "
                  "r10v=82.82k r11v=81.18k vos_up=9m vos_dn=-9m",
}

# Tensión en vacío, resistencia de la fuente, resistencia del inducido y movilidad del rotor.
POTENCIA = {
    "pila_9V_1ohm_marcha": (9, 1, 4.5, 1),
    "pila_9V_1ohm_bloqueo": (9, 1, 4.5, 0),
    "pila_nueva_9p6V_1ohm_marcha": (9.6, 1, 4.5, 1),
    "pila_gastada_7V_3ohm_marcha": (7, 3, 4.5, 1),
    "adaptador_9V_018ohm_marcha": (9, 0.18, 4.5, 1),
    "adaptador_9V_018ohm_bloqueo": (9, 0.18, 4.5, 0),
}


def ejecutar(trabajo, banco, nombre=None, cambios=()):
    nombre = nombre or banco
    texto = (RAIZ / f"{banco}.cir").read_text()
    for anterior, nuevo in cambios:
        if anterior not in texto:
            raise ValueError(f"{banco}: el patrón {anterior!r} no está presente")
        texto = texto.replace(anterior, nuevo, 1)
    texto = texto.replace(f"resultados/{banco}.dat", f"resultados/{nombre}.dat")
    (trabajo / f"{nombre}.cir").write_text(texto)
    proceso = subprocess.run(["ngspice", "-n", "-b", f"{nombre}.cir"], cwd=trabajo,
                             text=True, capture_output=True, check=False)
    salida = proceso.stdout + proceso.stderr
    (trabajo / "resultados" / f"{nombre}.txt").write_text(salida)
    datos = trabajo / "resultados" / f"{nombre}.dat"
    if proceso.returncode or any(e in salida.lower() for e in ("error:", "aborted", "timestep too small")) \
            or not datos.is_file():
        raise RuntimeError(f"{nombre}\n{salida}")
    with datos.open() as archivo:
        columnas = archivo.readline().split()
        filas = [dict(zip(columnas, map(float, linea.split()))) for linea in archivo]
    if len(filas) < 2 or not all(math.isfinite(v) for f in filas for v in f.values()):
        raise RuntimeError(f"{nombre} sin datos válidos")
    return filas


def escribir(trabajo, nombre, filas):
    with (trabajo / "resultados" / f"{nombre}.csv").open("w", newline="") as archivo:
        w = csv.DictWriter(archivo, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


def entradas(fila):
    """Niveles lógicos en las entradas IN1/IN2 del L293D (umbral 2,3 V = VIH mínimo)."""
    return tuple(int(fila[n] > 2.3) for n in ("v(drv_a)", "v(drv_b)"))


def verificar_control(trabajo):
    pruebas, umbrales, margen = [], [], []
    for caso, parametros in AJUSTES.items():
        ajuste = (("Vbat fuente", f"{parametros}\nVbat fuente"),)
        datos = ejecutar(trabajo, "seguimiento", f"seguimiento_{caso}", ajuste)
        for tiempo, escenario, esperado in SEGUIMIENTO:
            m = min(datos, key=lambda f: abs(f["time"] - tiempo))
            a, b = entradas(m)
            v = m["motor_v"]
            ok = (a == b and abs(v) < 0.25) if esperado == 0 else (a - b == esperado and esperado * v > 2)
            # Una entrada en bajo debe quedar por debajo de VIL máx. del L293D (1,5 V).
            bajos = [m[n] for n in ("v(drv_a)", "v(drv_b)") if m[n] <= 2.3]
            ok = ok and all(x < 1.5 for x in bajos)
            pruebas.append({"caso": caso, "tiempo_s": tiempo, "escenario": escenario, "esperado": esperado,
                            "in1": a, "in2": b, "in_bajo_max_V": round(max(bajos), 3) if bajos else "",
                            "motor_V": round(v, 3), "motor_A": round(m["motor_a"], 4), "cumple": ok})
        rampa = ejecutar(trabajo, "zona_muerta", f"zona_muerta_{caso}", ajuste)
        for antes, despues in zip(rampa, rampa[1:]):
            if entradas(antes) != entradas(despues):
                umbrales.append({"caso": caso, "tiempo_s": round(despues["time"], 4),
                                 "desde": entradas(antes), "hacia": entradas(despues),
                                 "diferencia_mV": round(despues["delta_ldr"] * 1000, 1)})
        oscuro = ejecutar(trabajo, "modo_comun", f"modo_comun_{caso}", ajuste)
        pines = ("v(ldr_up)", "v(ldr_dn)", "v(cmp_up_p)", "v(cmp_dn_p)")
        pico = [max(f[k] for k in pines) for f in oscuro]
        margen.append({"caso": caso, "entrada_maxima_V": round(max(pico), 3),
                       "margen_modo_comun_V": round(min(f["limite_temperatura"] - p for f, p in zip(oscuro, pico)), 3)})
    escribir(trabajo, "seguimiento", pruebas)
    escribir(trabajo, "zona_muerta", umbrales)
    escribir(trabajo, "modo_comun", margen)
    return pruebas, umbrales, margen


def verificar_potencia(trabajo):
    filas = []
    for caso, (voc, rb, rm, mov) in POTENCIA.items():
        cambios = [(".param voc=9 rbat=1 rmotor=4.5 mov=1", f".param voc={voc} rbat={rb} rmotor={rm} mov={mov}")]
        datos = ejecutar(trabajo, "alimentacion", caso, cambios)
        marcha = [f for f in datos if f["time"] > 0.2]
        filas.append({
            "caso": caso, "fuente_V": voc, "fuente_ohm": rb, "rotor": "libre" if mov else "bloqueado",
            "vbat_min_V": round(min(f["v(vbat)"] for f in datos), 3),
            "logica_min_V": round(min(f["v(v5)"] for f in datos), 3),
            "motor_final_V": round(marcha[-1]["motor_v"], 3),
            "motor_final_A": round(marcha[-1]["motor_a"], 3),
            "motor_pico_A": round(max(abs(f["motor_a"]) for f in datos), 3),
            "entrada_final_A": round(marcha[-1]["bat_a"], 3),
        })
    escribir(trabajo, "potencia", filas)
    pol = ejecutar(trabajo, "polaridad")[0]
    escribir(trabajo, "polaridad", [{"corriente_inversa_uA": round(abs(pol["bat_a"]) * 1e6, 2),
                                     "vbat_V": round(pol["v(vbat)"], 4), "logica_V": round(pol["v(v5)"], 4)}])
    return filas, pol


def main():
    with tempfile.TemporaryDirectory(prefix="solar-rev40-") as temporal:
        padre = Path(temporal)
        trabajo = padre / RAIZ.name
        (trabajo / "resultados").mkdir(parents=True)
        for nombre in ("modelos.lib", "sensores.inc"):
            shutil.copyfile(RAIZ.parent / nombre, padre / nombre)
        for patron in ("*.inc", "*.lib"):
            for archivo in RAIZ.glob(patron):
                shutil.copyfile(archivo, trabajo / archivo.name)
        pruebas, umbrales, margen = verificar_control(trabajo)
        potencia, pol = verificar_potencia(trabajo)
        destino = RAIZ / "resultados"
        destino.mkdir(exist_ok=True)
        for archivo in (trabajo / "resultados").iterdir():
            if archivo.suffix == ".csv":
                shutil.copyfile(archivo, destino / archivo.name)

    aprobadas = sum(p["cumple"] for p in pruebas)
    print(f"Seguimiento: {aprobadas}/{len(pruebas)}")
    for p in pruebas:
        if not p["cumple"]:
            print("  FALLA", p)
    for caso in AJUSTES:
        cambios = [u["diferencia_mV"] for u in umbrales if u["caso"] == caso]
        print(f"Zona muerta {caso}: transiciones en {cambios} mV")
    for m in margen:
        print(f"Modo común {m['caso']}: entrada máx. {m['entrada_maxima_V']} V, margen {m['margen_modo_comun_V']} V")
    for f in potencia:
        print(f"{f['caso']:30} VBAT mín {f['vbat_min_V']:6} V  lógica mín {f['logica_min_V']:6} V  "
              f"motor {f['motor_final_V']:6} V {f['motor_final_A']:6} A  pico {f['motor_pico_A']} A")
    print(f"Polaridad invertida: {abs(pol['bat_a']) * 1e6:.2f} µA, VBAT {pol['v(vbat)']:.4f} V, lógica {pol['v(v5)']:.4f} V")
    control = aprobadas == len(pruebas) and all(m["margen_modo_comun_V"] > 0 for m in margen)
    pilas = [f for f in potencia if f["caso"].startswith("pila_9V") or f["caso"].startswith("adaptador")]
    potencia_ok = all(f["logica_min_V"] >= 4.75 for f in pilas) and abs(pol["v(v5)"]) < 0.05
    print(f"Control: {control}. Alimentación con 9 V: {potencia_ok}.")
    return 0 if control and potencia_ok else 1


if __name__ == "__main__":
    sys.exit(main())
