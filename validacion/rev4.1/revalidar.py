#!/usr/bin/env python3
"""Valida en ngspice la revisión 4.1.

Primero comprueba que placa.inc tenga las mismas conexiones y valores que el
esquemático de KiCad. Después ejecuta seguimiento con finales de carrera, zona
muerta, modo común del LM393, alimentación, polaridad invertida y lazo cerrado
con linterna de celular, panel y motor. Termina con error si algo no cumple.
Ejecute desde esta carpeta:  python3 revalidar.py
"""

from concurrent.futures import ThreadPoolExecutor
import csv
import itertools
import math
import os
from pathlib import Path
import re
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

# Resistencias al 1 % y ±28 mV en la entrada del LM393: 9 mV de offset y 19 mV por
# 400 nA de corriente de polarización en 47 kOhm, ambos máximos de la hoja de datos.
AJUSTES = {
    "nominal": "",
    "desajuste_1": ".param r1v=1.782k r2v=1.818k r3v=46.53k r4v=626.2k r5v=47.47k r6v=613.8k "
                  "r10v=1.782k r11v=1.818k vos_up=-28m vos_dn=28m",
    "desajuste_2": ".param r1v=1.818k r2v=1.782k r3v=47.47k r4v=613.8k r5v=46.53k r6v=626.2k "
                  "r10v=1.818k r11v=1.782k vos_up=28m vos_dn=-28m",
}

# Tensión en vacío, resistencia de la fuente, resistencia del inducido y movilidad del rotor.
POTENCIA = {
    "pila_9V_1ohm_marcha": (9, 1, 4.5, 1),
    "pila_9V_1ohm_bloqueo": (9, 1, 4.5, 0),
    "pila_nueva_9p6V_1ohm_marcha": (9.6, 1, 4.5, 1),
    "pila_gastada_7V_3ohm_marcha": (7, 3, 4.5, 1),
    "adaptador_9V_018ohm_marcha": (9, 0.18, 4.5, 1),
    "adaptador_9V_018ohm_bloqueo": (9, 0.18, 4.5, 0),
    "adaptador_12V_018ohm_bloqueo": (12, 0.18, 4.5, 0),
}

# Lazo cerrado: (distancia en m, luz ambiente en lx). Linterna de 31,5 cd.
ESCENAS = [(0.15, 20), (0.15, 100), (0.15, 300), (0.2, 20), (0.2, 100), (0.2, 300), (0.3, 20), (0.3, 100)]
INERCIA = (2e-4, 4e-4, 6e-4)    # kg·m²: panel (1,5e-4 según el CAD) más el rotor reflejado
FRICCION = (0.0735, 0.097)      # N·m: 190 mA típicos y 250 mA máximos sin carga
FUENTE = (8, 9, 9.6)            # V en vacío, con 1 ohm
LDR_10LX = (8000, 20000)        # ohm: límites de la GL5528 a 10 lx
ERROR_MAX = 16                  # grados
LIMITE_MECANICO = 40            # grados
KICAD_CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")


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


def numero(texto):
    m = re.match(r"([\d.]+)\s*(meg|[kKunpRr]?)", texto)
    return float(m[1]) * {"meg": 1e6, "k": 1e3, "u": 1e-6, "n": 1e-9, "p": 1e-12}.get(m[2].lower(), 1)


def verificar_netlist():
    """Compara conexiones y valores de placa.inc con el esquemático de KiCad."""
    with tempfile.TemporaryDirectory() as tmp:
        red = Path(tmp) / "n.net"
        subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(red),
                        str(RAIZ.parents[1] / "PCB" / "solar_follower.kicad_sch")], check=True, capture_output=True)
        texto = red.read_text()
    valores = dict(re.findall(r'\(comp\s*\(ref "(\w+)"\)\s*\(value "([^"]*)"\)', texto))
    pines = {}
    for bloque in re.split(r"\(net\s+\(code", texto)[1:]:
        nombre = re.search(r'\(name "([^"]*)"\)', bloque)[1].lstrip("/").lower()
        for ref, pin in re.findall(r'\(ref "(\w+)"\)\s*\(pin "(\w+)"\)', bloque):
            pines[ref, pin] = {"+5v": "v5", "gnd": "0"}.get(nombre, nombre)
    parametros = dict(re.findall(r"(\w+)=([\w.]+)", (RAIZ / "parametros.inc").read_text()))
    spice = {}
    for linea in (RAIZ / "placa.inc").read_text().splitlines():
        campos = [{"c4i": "vbat", "c5i": "v5"}.get(c, c) for c in linea.split()]
        if campos and not campos[0].startswith("*"):
            spice[campos[0]] = campos[1:]
    fallos, vistos = [], set()

    def comparar(ref, esperado):
        vistos.add(ref)
        for pin, nodo in esperado.items():
            if pines.get((ref, str(pin))) != nodo:
                fallos.append(f"{ref}.{pin}: KiCad {pines.get((ref, str(pin)))}, SPICE {nodo}")

    for ref, c in spice.items():
        if re.fullmatch(r"[RC]\d+", ref):
            vistos.add(ref)
            if {pines.get((ref, "1")), pines.get((ref, "2"))} != set(c[:2]):
                fallos.append(f"{ref}: nodos distintos")
            valor = parametros[c[2].strip("{}")] if c[2].startswith("{") else c[2]
            if not math.isclose(numero(valor), numero(valores[ref]), rel_tol=1e-6):
                fallos.append(f"{ref}: KiCad {valores[ref]}, SPICE {valor}")
        elif re.fullmatch(r"D\d+", ref):      # KiCad: 1 = cátodo, 2 = ánodo
            comparar(ref, {2: c[0], 1: c[1]})
    a, b = spice["XU1A"], spice["XU1B"]
    comparar("U1", {3: a[0], 2: a[1], 1: a[2], 8: a[3], 5: b[0], 6: b[1], 7: b[2], 4: "0"})
    a, b = spice["XU2A"], spice["XU2B"]
    comparar("U2", {2: a[0], 1: a[1], 3: a[2], 8: a[3], 7: b[0], 6: b[2], 16: "v5", 4: "0", 5: "0", 12: "0", 13: "0"})
    comparar("U3", {1: spice["XU3"][0], 3: spice["XU3"][1], 2: "0"})
    comparar("J1", {1: "bat_in", 2: "0"})
    comparar("J3", {1: "mot_m", 2: "mot_b"})
    comparar("J4", {1: "ldr_up", 2: "0"})
    comparar("J5", {1: "ldr_dn", 2: "0"})
    comparar("J6", {1: "v5", 2: "0", 3: "ky_up"})
    comparar("J7", {1: "v5", 2: "0", 3: "ky_dn"})
    faltan = {r for r in valores if not r.startswith("H")} - vistos
    if faltan:
        fallos.append(f"sin cotejar: {sorted(faltan)}")
    return len(vistos), fallos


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


def simular_lazo(trabajo, nombre, objetivo=None, **p):
    cambios = [("Vbat fuente", ".param " + " ".join(f"{k}={v}" for k, v in p.items()) + "\nVbat fuente")] if p else []
    if objetivo is not None:
        cambios.append(("PWL(0 20 .8 20 .801 -20 1.6 -20 1.601 5 2.4 5)", str(objetivo)))
    return ejecutar(trabajo, "lazo", nombre, cambios)


def escalones(datos):
    """Error final, oscilación residual y conmutaciones de cada posición de la linterna."""
    salida = []
    for inicio in (0, 0.8, 1.6):
        tramo = [f for f in datos if inicio + 0.005 < f["time"] < inicio + 0.795]
        final = [f for f in tramo if f["time"] > inicio + 0.6]
        phi = [f["v(phi)"] for f in final]
        estados = [entradas(f) for f in tramo]
        salida.append((final[-1]["v(phi)"] - final[-1]["v(obj)"], max(phi) - min(phi),
                       sum(x != y for x, y in zip(estados, estados[1:]))))
    return salida


def verificar_lazo(trabajo):
    casos = list(itertools.product(ESCENAS, INERCIA, FRICCION, FUENTE, LDR_10LX))
    filas, topes, parejas = [], [], []

    def lazo(k):
        (dl, amb), j, tf, v, r10 = casos[k]
        return escalones(simular_lazo(trabajo, f"lazo_{k}", dl=dl, amb=amb, jp=j, tf=tf, voc=v, r10l=r10))

    def tope(c):
        j, tf, v, lado = c
        d = simular_lazo(trabajo, f"tope_{j}_{tf}_{v}_{lado}", objetivo=lado * 65, jp=j, tf=tf, voc=v)
        return max(abs(f["v(phi)"]) for f in d)

    def pareja(c):
        razon, il, dl, amb = c
        d = simular_lazo(trabajo, f"pareja_{razon}_{il}_{dl}_{amb}", desap=razon, il=il, dl=dl, amb=amb)
        return escalones(d) if il else [(0, max(abs(f["v(phi)"]) for f in d), 0)]

    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as ex:
        for ((dl, amb), j, tf, v, r10), res in zip(casos, ex.map(lazo, range(len(casos)))):
            for objetivo, (error, osc, conm) in zip((20, -20, 5), res):
                filas.append({"distancia_m": dl, "ambiente_lx": amb, "inercia_kgm2": j, "friccion_Nm": tf, "fuente_V": v,
                              "ldr_10lx_ohm": r10, "linterna_grados": objetivo, "error_grados": round(error, 1),
                              "oscilacion_grados": round(osc, 2), "conmutaciones": conm,
                              "cumple": osc < 1 and abs(error) <= ERROR_MAX})
        ct = list(itertools.product(INERCIA, FRICCION, FUENTE, (1, -1)))
        for (j, tf, v, lado), m in zip(ct, ex.map(tope, ct)):
            topes.append({"inercia_kgm2": j, "friccion_Nm": tf, "fuente_V": v, "sentido": lado,
                          "angulo_max_grados": round(m, 1), "cumple": m < LIMITE_MECANICO})
        cp = [(z, 31.5, dl, amb) for z in (0.8, 1.25) for dl, amb in ESCENAS]
        cp += [(z, 0, 0.2, amb) for z in (0.8, 1.25) for amb in (20, 100, 300, 500)]
        for (z, il, dl, amb), res in zip(cp, ex.map(pareja, cp)):
            e, o = max(abs(x[0]) for x in res), max(x[1] for x in res)
            parejas.append({"razon_LDR": z, "linterna": "encendida" if il else "apagada", "distancia_m": dl if il else "",
                            "ambiente_lx": amb, "error_max_grados": round(e, 1), "oscilacion_grados": round(o, 2),
                            "cumple": o < 1 and e <= 20})
    escribir(trabajo, "lazo", filas)
    escribir(trabajo, "finales_de_carrera", topes)
    escribir(trabajo, "ldr_desparejas", parejas)
    return filas, topes, parejas


def main():
    cotejados, fallos = verificar_netlist()
    print(f"KiCad y SPICE: {cotejados} componentes cotejados, {len(fallos)} diferencias")
    for f in fallos:
        print("  DIFERENCIA", f)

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
        lazo, topes, parejas = verificar_lazo(trabajo)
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
    potencia_ok = potencia_ok and all(f["motor_final_A"] < 0.6 for f in potencia)
    errores = sorted(abs(f["error_grados"]) for f in lazo)
    print(f"Lazo cerrado: {sum(f['cumple'] for f in lazo)}/{len(lazo)}. Error: mediana {errores[len(errores) // 2]}, "
          f"p95 {errores[int(.95 * len(errores))]}, máx {errores[-1]} grados. "
          f"Oscilación máx {max(f['oscilacion_grados'] for f in lazo)} grados, conmutaciones máx {max(f['conmutaciones'] for f in lazo)}")
    for dl, amb in ESCENAS:
        print(f"  {dl * 100:.0f} cm, {amb} lx: error máx {max(abs(f['error_grados']) for f in lazo if (f['distancia_m'], f['ambiente_lx']) == (dl, amb))}")
    print(f"Finales de carrera: {sum(f['cumple'] for f in topes)}/{len(topes)}, ángulo máx {max(f['angulo_max_grados'] for f in topes)} grados")
    print(f"LDR desparejas: {sum(f['cumple'] for f in parejas)}/{len(parejas)}, error máx {max(f['error_max_grados'] for f in parejas)}")
    for f in parejas:
        if not f["cumple"]:
            print("  FALLA", f)
    lazo_ok = all(f["cumple"] for f in lazo + topes + parejas)
    print(f"Netlist: {not fallos}. Control: {control}. Alimentación: {potencia_ok}. Lazo cerrado: {lazo_ok}.")
    return 0 if not fallos and control and potencia_ok and lazo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
