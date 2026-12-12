#!/usr/bin/env python3
"""Repite las pruebas de seguimiento y potencia con el circuito de la revisión 3.2."""

import csv
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent))
from simular import SEGUIMIENTO  # Instantes y criterios de la revisión inicial.


AJUSTES = {
    "nominal": "",
    "desajuste_1": ".param r1v=99k r2v=101k r3v=21.78k r4v=626.2k r5v=22.22k r6v=613.8k "
                  "r10v=81.18k r11v=82.82k vos_up=-9m vos_dn=9m",
    "desajuste_2": ".param r1v=101k r2v=99k r3v=22.22k r4v=613.8k r5v=21.78k r6v=626.2k "
                  "r10v=82.82k r11v=81.18k vos_up=9m vos_dn=-9m",
}

# Tensión en vacío, resistencia de fuente, resistencia de rotor, movilidad, Vtrip y shunt.
POTENCIA = {
    "9V_1ohm_arranque": (9, 1, 4.5, 1, 0.20, 0.22),
    "9V_1ohm_bloqueo": (9, 1, 4.5, 0, 0.20, 0.22),
    "9V_018ohm_bloqueo": (9, 0.18, 4.5, 0, 0.20, 0.22),
    "9V_1ohm_bloqueo_6ohm": (9, 1, 6, 0, 0.20, 0.22),
    "9V_1ohm_bloqueo_trip_bajo": (9, 1, 4.5, 0, 0.16, 0.2222),
    "9V_1ohm_bloqueo_trip_alto": (9, 1, 4.5, 0, 0.24, 0.2178),
    "7V_3ohm_arranque": (7, 3, 4.5, 1, 0.20, 0.22),
    "6p5V_6ohm_arranque": (6.5, 6, 4.5, 1, 0.20, 0.22),
}


def ejecutar(trabajo, banco, nombre=None, cambios=()):
    """Corre un banco de prueba con los parámetros del escenario."""
    nombre = nombre or banco
    texto = (RAIZ / f"{banco}.cir").read_text()
    for anterior, nuevo in cambios:
        if anterior not in texto:
            raise ValueError(f"{banco}: el patrón {anterior!r} no está presente")
        texto = texto.replace(anterior, nuevo, 1)
    texto = texto.replace(f"resultados/{banco}.dat", f"resultados/{nombre}.dat")
    deck = trabajo / f"{nombre}.cir"
    deck.write_text(texto)
    proceso = subprocess.run(
        ["ngspice", "-n", "-b", deck.name], cwd=trabajo, text=True,
        capture_output=True, check=False,
    )
    salida = proceso.stdout + proceso.stderr
    resultados = trabajo / "resultados"
    (resultados / f"{nombre}.txt").write_text(salida)
    datos = resultados / f"{nombre}.dat"
    errores = ("error:", "simulation(s) aborted", "timestep too small")
    if proceso.returncode or any(e in salida.lower() for e in errores) or not datos.is_file():
        raise RuntimeError(f"{nombre}\n{salida}")
    with datos.open() as archivo:
        columnas = archivo.readline().split()
        filas = [dict(zip(columnas, map(float, linea.split()))) for linea in archivo]
    if len(filas) < 2 or not all(math.isfinite(v) for fila in filas for v in fila.values()):
        raise RuntimeError(f"{nombre} tiene datos insuficientes o no finitos")
    return filas


def escribir(trabajo, nombre, filas):
    with (trabajo / "resultados" / f"{nombre}.csv").open("w", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)


def estado(fila):
    return tuple(int(fila[nodo] > 2.3) for nodo in ("v(drv_a)", "v(drv_b)"))


def verificar_control(trabajo):
    pruebas, umbrales, margen = [], [], []
    for caso, parametros in AJUSTES.items():
        ajustes = (("Vbat fuente", f"{parametros}\nVbat fuente"),)
        datos = ejecutar(trabajo, "seguimiento", f"seguimiento_{caso}", ajustes)
        for tiempo, escenario, esperado in SEGUIMIENTO:
            medida = min(datos, key=lambda fila: abs(fila["time"] - tiempo))
            a, b = estado(medida)
            v = medida["motor_v"]
            valido = (
                (a, b) == (0, 0) and abs(v) < 0.25 if esperado == 0
                else a - b == esperado and esperado * v > 2
            )
            pruebas.append({
                "caso": caso, "tiempo_s": tiempo, "escenario": escenario, "esperado": esperado,
                "drv_a": a, "drv_b": b, "motor_V": round(v, 4),
                "cumple": valido,
            })
        rampa = ejecutar(trabajo, "histeresis", f"histeresis_{caso}", ajustes)
        for antes, despues in zip(rampa, rampa[1:]):
            if estado(antes) == estado(despues):
                continue
            umbrales.append({
                "caso": caso, "tiempo_s": despues["time"], "desde": estado(antes),
                "hacia": estado(despues), "diferencia_mV": round(despues["delta_ldr"] * 1000, 1),
            })
        oscuro = ejecutar(trabajo, "modo_comun", f"modo_comun_{caso}", ajustes)
        pines = ("v(ldr_up)", "v(ldr_dn)", "v(cmp_up_p)", "v(cmp_dn_p)")
        maxima = [max(row[k] for k in pines) for row in oscuro]
        diferencia = min(row["limite_temperatura"] - pico for row, pico in zip(oscuro, maxima))
        margen.append({"caso": caso, "entrada_maxima_V": round(max(maxima), 3),
                       "margen_modo_comun_V": round(diferencia, 3)})
    escribir(trabajo, "seguimiento", pruebas)
    escribir(trabajo, "umbrales", umbrales)
    escribir(trabajo, "modo_comun", margen)
    return all(row["cumple"] for row in pruebas) and all(row["margen_modo_comun_V"] > 0 for row in margen)


def verificar_potencia(trabajo):
    filas = []
    for caso, (voc, rb, rm, mov, trip, shunt) in POTENCIA.items():
        cambios = [
            (".param voc=9 rbat=1 rmotor=4.5 mov=1", f".param voc={voc} rbat={rb} rmotor={rm} mov={mov}"),
            ("Vbat fuente", f".param trip={trip} shunt={shunt}\nVbat fuente"),
            ("v(vbat)=8", f"v(vbat)={max(0, voc - .28 - .03 * rb):.4f}"),
        ]
        datos = ejecutar(trabajo, "alimentacion", caso, cambios)
        final = datos[-1]
        filas.append({
            "caso": caso, "fuente_V": voc, "fuente_ohm": rb, "inducido_ohm": rm,
            "limite_nominal_A": round(trip / shunt, 3),
            "vbat_min_V": round(min(r["v(vbat)"] for r in datos), 3),
            "logica_min_V": round(min(r["v(v5)"] for r in datos), 3),
            "motor_rail_min_V": round(min(r["motor_supply"] for r in datos), 3),
            "motor_rail_max_V": round(max(r["motor_supply"] for r in datos), 3),
            "motor_pico_A": round(max(abs(r["motor_a"]) for r in datos), 3),
            "motor_final_A": round(final["motor_a"], 3),
            "motor_final_V": round(final["motor_v"], 3),
            "entrada_pico_A": round(max(r["bat_a"] for r in datos), 3),
            "supervisor_final_V": round(final["v(motor_ready)"], 3),
        })
    escribir(trabajo, "potencia", filas)
    polaridad = ejecutar(trabajo, "polaridad")[0]
    encendido = ejecutar(trabajo, "encendido")
    listo = next(r["time"] for r in encendido if r["v(motor_ready)"] > 2.5)
    frio = max(abs(r["motor_a"]) for r in encendido if r["time"] < listo - 0.005)
    escribir(trabajo, "proteccion", [
        {"magnitud": "corriente_inversa_uA", "valor": round(abs(polaridad["bat_a"]) * 1e6, 1)},
        {"magnitud": "VBAT_con_entrada_invertida_V", "valor": round(polaridad["v(vbat)"], 4)},
        {"magnitud": "habilitacion_al_encender_ms", "valor": round(listo * 1e3, 2)},
        {"magnitud": "motor_antes_de_habilitacion_mA", "valor": round(frio * 1e3, 4)},
    ])
    nominales = [r for r in filas if r["fuente_V"] == 9]
    return (
        all(r["motor_pico_A"] <= r["limite_nominal_A"] + .01 and r["motor_rail_max_V"] < 6
            and r["vbat_min_V"] >= 6.5 for r in nominales)
        and abs(polaridad["v(v5)"]) < 0.05 and frio < 0.001
    )


def main():
    with tempfile.TemporaryDirectory(prefix="solar-rev32-") as temporal:
        padre = Path(temporal)
        trabajo = padre / RAIZ.name
        trabajo.mkdir()
        (trabajo / "resultados").mkdir()
        for filename in ("modelos.lib", "sensores.inc"):
            shutil.copyfile(RAIZ.parent / filename, padre / filename)
        for patron in ("*.inc", "*.lib"):
            for archivo in RAIZ.glob(patron):
                shutil.copyfile(archivo, trabajo / archivo.name)
        control = verificar_control(trabajo)
        potencia = verificar_potencia(trabajo)
        destino = RAIZ / "resultados"
        destino.mkdir(exist_ok=True)
        for archivo in (trabajo / "resultados").iterdir():
            shutil.copyfile(archivo, destino / archivo.name)
    print(f"Seguimiento y modo común: {control}. Potencia nominal: {potencia}.")
    return 0 if control and potencia else 1


if __name__ == "__main__":
    sys.exit(main())
