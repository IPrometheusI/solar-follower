#!/usr/bin/env python3
"""Ejecuta los bancos ngspice y resume las comprobaciones en CSV."""
import csv
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ORIGEN = Path(__file__).resolve().parent
RESULTADOS = ORIGEN / "resultados"

# V en vacío, resistencia serie (Ω), resistencia de inducido (Ω), rotor móvil.
ALIMENTACION = {
    "9V_1ohm_movil": (9, 1, 4.5, 1),
    "9V_1ohm_bloqueado": (9, 1, 4.5, 0),
    "9V_1ohm_bloqueado_6ohm": (9, 1, 6, 0),
    "9V_baja_impedancia_movil": (9, 0.1, 4.5, 1),
    "9V_baja_impedancia_bloqueado": (9, 0.1, 4.5, 0),
    "7p5V_baja_impedancia_movil": (7.5, 0.1, 4.5, 1),
    "7p5V_baja_impedancia_bloqueado": (7.5, 0.1, 4.5, 0),
    "7V_3ohm_movil": (7, 3, 4.5, 1),
    "6p5V_6ohm_movil": (6.5, 6, 4.5, 1),
}

# Resistencias superiores (Ω) y offsets en los dos comparadores (V).
HISTERESIS = {
    "nominal": (100_000, 100_000, 0, 0),
    "desajuste_1": (99_000, 101_000, 0.007, -0.007),
    "desajuste_2": (101_000, 99_000, -0.007, 0.007),
}

# Cada muestra se toma dentro de una meseta. El signo se refiere a J3.1 - J3.2.
SEGUIMIENTO = [
    (0.120, "LDR superior más iluminada", 1),
    (0.220, "KY_DN detecta obstáculo", 0),
    (0.252, "KY_DN vuelve a liberar A", 1),
    (0.300, "KY_DN desconectado", 0),
    (0.480, "LDR iguales tras giro A", 0),
    (0.650, "Giro B con KY_DN todavía activo", -1),
    (0.795, "KY_UP detecta obstáculo", 0),
    (0.860, "KY_UP vuelve a liberar B", -1),
    (0.990, "LDR iguales tras giro B", 0),
    (1.180, "LDR inferior más iluminada", -1),
    (1.265, "KY_UP detecta obstáculo nuevamente", 0),
    (1.345, "KY_UP desconectado", 0),
    (1.425, "Ambos finales de carrera activos", 0),
    (1.620, "Giro A con KY_UP todavía activo", 1),
]


def simular(trabajo, banco, nombre=None, origen=None):
    """Ejecuta un deck y comprueba que ngspice produjo datos de ese caso."""
    nombre = nombre or banco
    deck = origen or (ORIGEN / f"{banco}.cir").read_text()
    deck = deck.replace(f"resultados/{banco}.dat", f"resultados/{nombre}.dat")
    (trabajo / f"{nombre}.cir").write_text(deck)
    proceso = subprocess.run(
        ["ngspice", "-n", "-b", f"{nombre}.cir"], cwd=trabajo, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
    )
    (trabajo / "resultados" / f"{nombre}.txt").write_text(proceso.stdout)
    datos = trabajo / "resultados" / f"{nombre}.dat"
    if proceso.returncode or re.search(
        r"(?im)^\s*(error[: ]|fatal|.*(?:aborted|timestep too small))", proceso.stdout
    ) or not datos.is_file():
        raise RuntimeError(f"Falló {nombre}\n{proceso.stdout}")
    with datos.open() as archivo:
        columnas = archivo.readline().split()
        filas = [dict(zip(columnas, map(float, linea.split()))) for linea in archivo]
    if len(filas) < 2:
        raise RuntimeError(f"{nombre} produjo una serie incompleta")
    return filas


def escribir_csv(trabajo, nombre, filas):
    with (trabajo / "resultados" / f"{nombre}.csv").open("w", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def resumir_seguimiento(trabajo):
    datos = simular(trabajo, "seguimiento")
    filas = []
    for instante, prueba, esperado in SEGUIMIENTO:
        muestra = min(datos, key=lambda fila: abs(fila["time"] - instante))
        a = muestra["v(drv_a)"] > 2.3
        b = muestra["v(drv_b)"] > 2.3
        voltaje = muestra["motor_v"]
        direccion = int(a) - int(b)
        cumple = direccion == esperado and (
            abs(voltaje) < 0.25 if esperado == 0 else esperado * voltaje > 2
        )
        filas.append({
            "segundos": instante, "prueba": prueba, "direccion_esperada": esperado,
            "drv_a": int(a), "drv_b": int(b), "motor_V": round(voltaje, 4),
            "motor_A": round(muestra["motor_a"], 5),
            "delta_ldr_V": round(muestra["delta_ldr"], 4),
            "resultado": "Cumple" if cumple else "Falla",
        })
    escribir_csv(trabajo, "pruebas_seguimiento", filas)


def resumir_histeresis(trabajo):
    plantilla = (ORIGEN / "histeresis.cir").read_text()
    filas = []
    for caso, (r1, r2, vos_a, vos_b) in HISTERESIS.items():
        nombre = "histeresis" if caso == "nominal" else f"histeresis_{caso}"
        deck = plantilla.replace(
            "Vbat fuente",
            f".param r1v={r1} r2v={r2} vos_up={vos_a} vos_dn={vos_b}\nVbat fuente",
        )
        datos = simular(trabajo, "histeresis", nombre, deck)
        for anterior, actual in zip(datos, datos[1:]):
            estado_previo = tuple(int(anterior[p] > 2.3) for p in ("v(drv_a)", "v(drv_b)"))
            estado_actual = tuple(int(actual[p] > 2.3) for p in ("v(drv_a)", "v(drv_b)"))
            if estado_previo == estado_actual:
                continue
            rup = actual["v(rup)"] * 1000
            rdn = actual["v(rdn)"] * 1000
            delta_divisores = actual["v(v5)"] * (rup / (r1 + rup) - rdn / (r2 + rdn))
            filas.append({
                "caso": caso, "segundos": actual["time"],
                "drv_a_anterior": estado_previo[0], "drv_b_anterior": estado_previo[1],
                "drv_a": estado_actual[0], "drv_b": estado_actual[1],
                "ldr_up_kohm": round(actual["v(rup)"], 3),
                "delta_divisores_V": round(delta_divisores, 4),
                "delta_ldr_previo_V": round(anterior["delta_ldr"], 4),
                "delta_ldr_posterior_V": round(actual["delta_ldr"], 4),
            })
    escribir_csv(trabajo, "umbrales_histeresis", filas)


def resumir_alimentacion(trabajo):
    plantilla = (ORIGEN / "alimentacion.cir").read_text()
    filas = []
    for caso, (voc, rbat, rmotor, mov) in ALIMENTACION.items():
        deck = plantilla.replace(
            ".param voc=9 rbat=1 rmotor=4.5 mov=1",
            f".param voc={voc} rbat={rbat} rmotor={rmotor} mov={mov}",
        )
        vbat_inicial = voc - 0.108 * rbat - 0.29
        deck = deck.replace("v(vbat)=8", f"v(vbat)={vbat_inicial:.4f}")
        datos = simular(trabajo, "alimentacion", f"alimentacion_{caso}", deck)
        arranque = [fila for fila in datos if fila["time"] >= 0.009]
        final = datos[-1]
        dt = datos[1]["time"] - datos[0]["time"]
        sobre_600_mA = sum(fila["motor_a"] > 0.6 for fila in arranque) * dt
        filas.append({
            "caso": caso, "fuente_V": voc, "res_fuente_ohm": rbat, "res_motor_ohm": rmotor,
            "j1_min_V": round(min(fila["v(bat_in)"] for fila in arranque), 3),
            "vbat_min_V": round(min(fila["v(vbat)"] for fila in arranque), 3),
            "logica_min_V": round(min(fila["v(v5)"] for fila in arranque), 3),
            "motor_max_V": round(max(fila["motor_v"] for fila in arranque), 3),
            "motor_final_V": round(final["motor_v"], 3),
            "motor_pico_A": round(max(fila["motor_a"] for fila in arranque), 3),
            "motor_final_A": round(final["motor_a"], 3),
            "tiempo_sobre_600mA_ms": round(sobre_600_mA * 1000, 2),
            "fuente_pico_A": round(max(fila["bat_a"] for fila in arranque), 3),
            "p_u4_camino_final_W": round(final["p_u4_camino"], 3),
        })
    escribir_csv(trabajo, "pruebas_alimentacion", filas)


def main():
    RESULTADOS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="solar-spice-") as carpeta:
        trabajo = Path(carpeta)
        (trabajo / "resultados").mkdir()
        for patron in ("*.inc", "*.lib"):
            for archivo in ORIGEN.glob(patron):
                shutil.copyfile(archivo, trabajo / archivo.name)
        resumir_seguimiento(trabajo)
        resumir_histeresis(trabajo)
        resumir_alimentacion(trabajo)
        simular(trabajo, "modo_comun")
        simular(trabajo, "polaridad")
        for archivo in (trabajo / "resultados").iterdir():
            shutil.copyfile(archivo, RESULTADOS / archivo.name)
    print(f"Resultados SPICE en {RESULTADOS}")


if __name__ == "__main__":
    main()
