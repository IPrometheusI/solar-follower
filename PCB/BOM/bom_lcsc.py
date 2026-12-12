#!/usr/bin/env python3
"""Genera el BOM para la herramienta de BOM de LCSC (https://www.lcsc.com/bom).

Referencias y cantidades salen del esquemático (kicad-cli). Precio y existencias salen de la copia
local del catálogo de JLCPCB/LCSC que descarga el servidor MCP de KiCad (download_jlcpcb_database);
otra ruta se indica con JLCPCB_DB. La copia solo trae piezas en existencia: si una falta, se agotó.

También agrega las piezas que van fuera de la placa (fotoresistencias, sensores KY-032 y motor).
LCSC no vende motorreductores ni los módulos KY-032: salen al final, sin código LCSC, como compra en
CRCibernética (San José, Costa Rica). La herramienta de LCSC deja esas filas sin emparejar.

Uso, desde PCB:  python3 BOM/bom_lcsc.py
"""
import csv
import io
import json
import os
import re
import sqlite3
import subprocess
import tempfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
SCH = os.path.join(PCB, "solar_follower.kicad_sch")
CSV = os.path.join(HERE, "BOM_LCSC.csv")
DB = os.environ.get("JLCPCB_DB", os.path.expanduser("~/Library/Application Support/kicad-mcp/jlcpcb_parts.db"))
KICAD_CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")

# Valor en el esquemático -> (código LCSC, nota)
PARTES = {
    "100nF": ("C1620058", "Vishay K104K10X7RF5UL2, X7R 50 V, patas a 2,5 mm"),
    "100uF 25V": ("C4155448", "Vishay, D6,3 x 12,5 mm, patas a 2,5 mm"),
    "47uF": ("C88724", "Rubycon 25 V, D5 x 11 mm, patas a 2 mm (salida del LDO, ≥ 22 µF)"),
    "PWR": ("C99771", "LED rojo de 3 mm; la pata larga (ánodo) va hacia R7"),
    "1N5819": ("C110032", "Schottky 1 A 40 V; la banda (cátodo) va hacia C6"),
    "BAT_9V": ("C3095842", "Jack 5,5/2,1 mm, centro positivo (la misma parte usada en MUX7)"),
    "MOTOR": ("C3819527", "Phoenix Contact PT 1,5/2-3,5-H (1984617), paso 3,5 mm"),
    "LDR_UP": ("C492401", "Header macho 1x2, 2,54 mm"),
    "LDR_DN": ("C492401", "Header macho 1x2, 2,54 mm"),
    "KY032_UP": ("C49257", "Header macho 1x3, 2,54 mm"),
    "KY032_DN": ("C49257", "Header macho 1x3, 2,54 mm"),
    "100k": ("C172965", "YAGEO MFR-25 1 %, 1/4 W"),
    "22k": ("C172986", "YAGEO MFR-25 1 %, 1/4 W"),
    "470k": ("C173019", "YAGEO MFR-25 1 %, 1/4 W"),
    "1k": ("C1364484", "YAGEO MFR-25 1 %, 1/4 W; R7 se monta en vertical"),
    "ON/OFF": ("C221829", "C&K OS102011MS2QN1: contactos de 100 mA a 12 V, menos que la corriente del motor"),
    "LM358": ("C5213", "Texas Instruments LM358P (el catálogo no indica el fabricante; la hoja de datos es de TI)"),
    "74HCT04": ("C50939", ""),
    "74HCT08": ("C273646", ""),
    "L293D": ("C12340", "STMicroelectronics, con diodos de rueda libre integrados"),
    "LM2940CT-5.0": ("C9413", "LDO de 5 V y 1 A en TO-220"),
}

# Piezas que no están en la placa: (referencias, cantidad, valor, código LCSC o None, datos si es externa, nota)
# Precios de CRCibernética en USD sin IVA, consultados el 2026-12-11.
FUERA_DE_PLACA = [
    ("LDR1, LDR2", 2, "GL5528", "C10081", None,
     "Fotoresistencias, una en cada extremo del panel; se conectan a J4 y J5 (10-20 kΩ con luz, 1 MΩ a oscuras)"),
    ("KY1, KY2", 2, "KY-032", None,
     dict(proveedor="CRCibernética", parte="Infrared Obstacle Avoidance Module", codigo="SEN-CB0006", precio=2.95, unidades=1,
          enlace="https://crcibernetica.com/infrared-obstacle-avoidance-module/"),
     "Equivalente al KY-032: salida TTL en bajo con obstáculo. Pines del módulo - / + / S / EN: "
     "cablear + a J6/J7-1, - a J6/J7-2 (G) y S a J6/J7-3; EN queda libre"),
    ("M1", 1, "Motorreductor", None,
     dict(proveedor="CRCibernética", parte="Gear Motor DG01D (2 motors) Male Connector", codigo="ROB-CBDG01D-M", precio=7.49, unidades=2,
          enlace="https://crcibernetica.com/gear-motor-dg01d-2-motors-male-connector/"),
     "Paquete de 2 motores (el segundo queda de repuesto). DG01D: 48:1, 4,5 V óptimo / 6 V máx., 90 RPM, "
     "190 mA sin carga, 1 A bloqueado. Con batería nueva recibe ~6-7 V; para quedar dentro de 6 V use un "
     "adaptador de 7,5 V en J1"),
]


def precio(escalones, cantidad):
    """Precio unitario del escalón que corresponde; si el siguiente sale más barato en total, lo usa."""
    escalones = sorted((e["qty"], e["price"]) for e in escalones)
    pedido = max(cantidad, escalones[0][0])
    unitario = [u for q, u in escalones if q <= pedido][-1]
    for q, u in escalones:
        if q > pedido and q * u < pedido * unitario:
            pedido, unitario = q, u
    return pedido, unitario


def componentes():
    """{(valor, huella): [referencias]} de las piezas que van en el BOM del esquemático."""
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, "bom.csv")
        subprocess.run([KICAD_CLI, "sch", "export", "bom", "--fields", "Reference,Value,Footprint",
                        "--group-by", "", "--exclude-dnp", "-o", ruta, SCH], capture_output=True, check=True)
        with open(ruta, encoding="utf-8") as fh:
            salida = fh.read()
    grupos = defaultdict(list)
    for fila in csv.DictReader(io.StringIO(salida)):
        for ref in re.split(r"\s*,\s*", fila["Reference"]):
            grupos[(fila["Value"], fila["Footprint"])].append(ref)
    return grupos


def main():
    if not os.path.exists(DB):
        raise SystemExit(f"No está la base de piezas en {DB}: descárgala con download_jlcpcb_database o indica JLCPCB_DB")
    con = sqlite3.connect(DB)
    grupos = componentes()
    desconocidos = sorted(v for v, _ in grupos if v not in PARTES)
    if desconocidos:
        raise SystemExit(f"Sin código LCSC para: {desconocidos}")

    def fila_lcsc(codigo, cantidad, refs, valor, huella, nota):
        r = con.execute("select mfr_part, manufacturer, stock, price_json, datasheet from components where lcsc=?", (codigo,)).fetchone()
        if not r:
            raise SystemExit(f"{codigo} ({valor}) no está en la base: se agotó o la base es vieja")
        parte, fabricante, existencias, escalones, hoja = r
        if not fabricante and "ti.com" in (hoja or ""):
            fabricante = "Texas Instruments"
        pedido, unitario = precio(json.loads(escalones), cantidad)
        return [pedido, codigo, parte, fabricante, refs, valor, huella, existencias, f"{unitario:.4f}", f"{pedido * unitario:.2f}", nota]

    orden = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))
    # Una fila por código LCSC: valores distintos con la misma parte (p. ej. J4 y J5) se juntan
    por_codigo = {}
    for (valor, huella), refs in grupos.items():
        codigo, nota = PARTES[valor]
        g = por_codigo.setdefault(codigo, dict(refs=[], valores=[], huella=huella, nota=nota))
        g["refs"] += refs
        g["valores"].append(valor)
    filas = []
    for codigo, g in sorted(por_codigo.items(), key=lambda kv: orden(sorted(kv[1]["refs"], key=orden)[0])):
        refs = sorted(g["refs"], key=orden)
        valores = ", ".join(sorted(set(g["valores"])))
        filas.append(fila_lcsc(codigo, len(refs), ", ".join(refs), valores, g["huella"], g["nota"]))
    externas = []
    for refs, cantidad, valor, codigo, datos, nota in FUERA_DE_PLACA:
        if codigo:
            filas.append(fila_lcsc(codigo, cantidad, refs, valor, "Fuera de la placa", nota))
        else:
            paquetes = -(-cantidad // datos["unidades"])
            externas.append([paquetes, "", f'{datos["codigo"]}: {datos["parte"]}', datos["proveedor"], refs, valor,
                             "Fuera de la placa", "", f'{datos["precio"]:.2f}', f'{paquetes * datos["precio"]:.2f}',
                             f'COMPRA EN {datos["proveedor"].upper()} (no está en LCSC), precio sin IVA. {nota}. {datos["enlace"]}'])

    faltan = [f"{f[1]} ({f[7]} < {f[0]})" for f in filas if f[7] < f[0]]
    total = sum(float(f[9]) for f in filas)
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    # Encabezados en inglés: son los que la herramienta de BOM de LCSC reconoce sola al subir el archivo
    with open(CSV, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Quantity", "LCSC Part Number", "Manufacture Part Number", "Manufacturer", "Designator", "Value",
                    "Footprint", "Stock", "Unit Price (USD)", "Subtotal (USD)", "Nota"])
        w.writerows(filas + externas)
    for f in filas:
        print(f"{f[1]:10} {f[2][:24]:24} x{f[0]:<3} {float(f[8]):>7.4f} {float(f[9]):>6.2f} USD  existencias {f[7]}")
    for f in externas:
        print(f"{'externa':10} {f[2][:24]:24} x{f[0]:<3} {float(f[8]):>7.2f} {float(f[9]):>6.2f} USD  {f[3]}")
    fecha = con.execute("select datetime(max(last_updated), 'unixepoch') from components").fetchone()[0]
    print(f"{len(filas)} líneas LCSC, {sum(f[0] for f in filas)} piezas, {total:.2f} USD sin envío; catálogo del {fecha}")
    print(f"{len(externas)} líneas de compra externa, {sum(float(f[9]) for f in externas):.2f} USD sin IVA")
    if faltan:
        print("SIN EXISTENCIAS SUFICIENTES:", ", ".join(faltan))
    print(f"Escrito {os.path.relpath(CSV)}")


if __name__ == "__main__":
    main()
