# PCB del seguidor solar · revisión 4.0

Proyecto KiCad 10 de la placa de control y accionamiento de la
[versión 2 del seguidor solar](../README.md#versión-2-control-analógico-en-pcb).
La revisión 4.0 elimina las compuertas lógicas que usaban la versión 1 y las
revisiones anteriores de la placa: el control es analógico, con **tres
integrados, todo through-hole y alimentación con una pila de 9 V**. Conserva las
dos correcciones de la revisión 3.2 que sí hacían falta (zona muerta y modo común).
La placa mantiene el contorno de **76,5 × 48 mm**, los agujeros H2/H3/H4 y la
posición de J1, J3, J4–J7 y D1, de modo que sigue encajando en la
[carcasa 3D](../3D/README.md).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/render_3d_top.png" alt="Cara superior de la PCB rev 4.0" width="420"><br>
      <sub>Cara superior: logo del TEC y autores</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/render_3d_bottom.png" alt="Cara inferior de la PCB rev 4.0" width="420"><br>
      <sub>Cara inferior: ecuaciones del circuito</sub>
    </td>
  </tr>
</table>

| Archivo | Uso |
| --- | --- |
| [Proyecto KiCad](solar_follower.kicad_pro) | Esquemático y placa. |
| [Esquemático PDF](docs/esquematico.pdf) | Conexiones y notas de diseño. |
| [Gerbers para fabricar](fabricacion/solar_follower_gerbers.zip) | Paquete listo para JLCPCB. |
| [BOM de la placa](BOM/BOM.csv) | Valores, referencias y huellas. |
| [BOM de compra LCSC](BOM/BOM_LCSC.csv) | Códigos LCSC, existencias y precios para una placa. |
| [Validación en ngspice](../validacion/rev4.0/README.md) | Seguimiento, zona muerta, modo común y alimentación. |

## Cambios respecto a la revisión 3.2

| | Rev 3.2 | Rev 4.0 |
| --- | --- | --- |
| Integrados | LM358, 74HCT04, 74AHCT08, DRV8833, K7805, MCP100 | LM393, L293D, L7805 |
| Componentes por placa | 42 | 29 |
| Montaje superficial | 9 (incluido un HTSSOP con pad térmico) | ninguno |
| Alimentación | adaptador regulado de 9 V y 1,5 A (≥ 8 V en U5) | pila de 9 V o adaptador de 7,5–12 V |
| Costo por placa en LCSC | 11,73 USD | 6,44 USD |

Se eliminaron el interruptor SW1 (la placa se apaga desconectando el jack), el
MOSFET Q1, el supervisor de arranque, la ferrita, la medida de corriente y las
dos compuertas lógicas.

## Control

- **Divisores de las LDR.** R1/R2 (100 kΩ) a +5 V; R10/R11 (82 kΩ) en paralelo
  con cada LDR limitan la tensión a ≤ 2,3 V en penumbra, dentro del modo común
  del LM393.
- **Zona muerta.** R3/R5 (22 kΩ) en serie y R4/R6 (620 kΩ) a +5 V desplazan
  unos 0,1 V las entradas no inversoras de U1. Con luz pareja ambas salidas
  quedan en alto, las dos entradas del L293D quedan en 1 y el motor frena. El
  motor gira solo si la diferencia entre las LDR supera ≈ ±0,12 V.
- **Comparador.** U1 (LM393) tiene salidas de colector abierto con pull-up de
  10 kΩ (R8/R9). Sus salidas, DRV_A y DRV_B, van directo a IN1/IN2 del L293D:
  no hacen falta inversores ni compuertas AND.
- **Finales de carrera.** D3 y D4 (1N4148) forman una AND de diodos: cuando un
  KY-032 detecta el extremo (salida en bajo), lleva a 0 la entrada que mueve el
  panel hacia ese extremo y el motor frena. Si se desconecta un KY-032, ese
  final de carrera deja de bloquear, igual que en la maqueta de la versión 1.

| Luz | DRV_A (IN1) | DRV_B (IN2) | Motor |
| --- | --- | --- | --- |
| LDR superior más iluminada | 1 (0 si KY_DN activo) | 0 | giro A (M+ positivo) |
| LDR inferior más iluminada | 0 | 1 (0 si KY_UP activo) | giro B |
| Dentro de la zona muerta | 1 | 1 | freno |

Si el panel se mueve al revés respecto a la luz, invierta los dos cables del motor en J3.

## Alimentación

Jack J1 (5,5/2,1 mm, centro positivo) → D2 (1N4007) → VBAT. D2 protege contra
la polaridad invertida y su caída de ≈ 0,9 V, sumada a la del L293D, deja el
motor DG01D en ≈ 6 V con una pila de 9 V, su tensión máxima. U3 (L7805)
genera los +5 V de la lógica, las LDR y los KY-032. C4 (100 µF) y C3 (100 nF)
filtran VBAT; C5 (10 µF) estabiliza la salida del regulador.

Con la pila completamente nueva (9,6 V) el motor recibe ≈ 6,3 V, un poco por
encima de los 6 V del DG01D; como el seguidor mueve el motor a ratos, es
aceptable. Un motor bloqueado consume ≈ 0,9–1,0 A: el L293D lo soporta como
pico y tiene protección térmica, pero conviene no mantener el bloqueo.

| Conector | Pines |
| --- | --- |
| J1 | Jack 5,5/2,1 mm (PJ-102A), centro positivo. |
| J3 | 1 = M+, 2 = M−. |
| J4 / J5 | 1 = señal LDR, 2 = GND. |
| J6 / J7 | 1 = +5 V, 2 = GND, 3 = salida KY-032. |

## Fabricación (JLCPCB)

Suba [`fabricacion/solar_follower_gerbers.zip`](fabricacion/solar_follower_gerbers.zip)
con 2 capas, FR-4, 1,6 mm y cobre de 1 oz. El DRC con las reglas de JLCPCB
([`solar_follower.kicad_dru`](solar_follower.kicad_dru)) da cero errores y cero
conexiones pendientes, y la placa coincide con el esquemático. Quedan dos avisos
`lib_footprint_mismatch` en J1 y J3 porque se quitó la serigrafía que caía sobre
el borde.

| Parámetro | Diseño | Mínimo JLCPCB |
| --- | --- | --- |
| Pistas | 0,35 mm señal, 0,8 mm +5 V/GND, 1,0 mm VBAT y motor | 0,10 mm |
| Separación | 0,25–0,30 mm (planos de GND a 0,4 mm) | 0,10 mm |
| Cobre al borde | 0,5 mm | 0,2 mm |
| Taladro mínimo | 0,8 mm | 0,15 mm |
| Serigrafía | texto ≥ 1,0 mm, líneas 0,15 mm | 1,0 / 0,15 mm |

## Lista de compra

La [lista de compra](BOM/BOM_LCSC.csv) incluye solo los componentes que se
montan en la placa, con la cantidad de **una placa** en la columna `Quantity`.
Las 19 líneas tienen existencias en LCSC (consulta del 12 de diciembre de 2026).
Una placa cuesta **6,44 USD**. La columna `LCSC Min. Order` indica el pedido
mínimo de cada código; al subir el archivo en [lcsc.com/bom](https://www.lcsc.com/bom)
LCSC ajusta las cantidades y el pedido queda en 17,88 USD sin envío. Para
actualizar precios y existencias, ejecute `python3 BOM/bom_lcsc.py --live` desde
esta carpeta.

El L293D de STMicroelectronics (3,31 USD) es la pieza más cara; la nota de su
fila indica dos alternativas de LCSC más baratas. Las fotoresistencias, los
módulos KY-032 y el motor DG01D se conectan fuera de la placa y no forman parte
de este BOM.

## Pendiente de comprobar en físico

- El sentido de giro respecto a la luz con el montaje real (se corrige en J3).
- La calibración de los KY-032 en la carcasa.
- La altura de U3 (TO-220 vertical, ≈ 16 mm) bajo la tapa; el K7805 de la
  revisión 3.2 medía 17,5 mm.
