# PCB del seguidor solar · revisión 3.2

Proyecto KiCad 10 para un seguidor de un eje. Esta revisión incorpora una zona
de parada para las LDR, un puente H con limitación de corriente y una
alimentación conmutada de 5 V. La placa conserva el contorno de **76,5 × 48 mm**,
los tres agujeros de montaje y la posición de los conectores externos.

| Archivo | Uso |
| --- | --- |
| [Proyecto KiCad](solar_follower.kicad_pro) | Abrir el esquemático y la placa. |
| [Esquemático PDF](docs/esquematico.pdf) | Consultar las conexiones y el pinout. |
| [BOM de la revisión 3.2](BOM/BOM.csv) | Valores, referencias y huellas de la placa actual. |
| [Revalidación en ngspice](../validacion/rev3.2/README.md) | Pruebas de giro, parada, límites de carrera y alimentación. |
| [Archivos de fabricación anteriores](fabricacion/README.md) | Gerbers y taladros de la revisión anterior. |

## Control

R4 y R6, de 620 kΩ, se conectan a +5 V y fijan el desplazamiento que crea la
zona de parada. R3 y R5 se mantienen en 22 kΩ. R10 y R11, de 82 kΩ, están en
paralelo con las LDR y limitan el modo común del LM358 en penumbra. Monte las
resistencias de esta red con tolerancia del 1 %. Los finales de carrera
KY-032 conservan su polaridad activa en bajo.

Las compuertas U2C y U2D convierten los mandos existentes a la tabla de
verdad del DRV8833. Cuando ambos mandos están inactivos, ambas entradas del
puente quedan altas y el motor entra en freno. El puente B permanece
inactivo. R12, de 0,22 Ω y 0,5 W, configura la limitación de corriente del
puente A alrededor de 0,91 A nominales. La tolerancia del umbral interno
explica el intervalo calculado de 0,72 a 1,10 A. [Hoja de datos del DRV8833](https://www.ti.com/lit/ds/symlink/drv8833.pdf)

## Alimentación

Use **9 V DC, centro positivo**, con una fuente capaz de entregar **1,5 A**
para el prototipo. SW1 gobierna la puerta del MOSFET Q1. D2 y Q1 conducen la
alimentación hacia U5, un TSR 2-2450 de 5 V y 2 A. U5 alimenta el motor y, a
través de FB1, los 5 V de lógica. U6 habilita el puente cuando la alimentación
de lógica se estabiliza. La capacidad de una batería alcalina rectangular de
9 V para sostener los arranques queda pendiente de medir. [TSR 2-2450](https://www.tracopower.com/int/model/tsr-2-2450) · [MCP100](https://www.microchip.com/en-us/product/MCP100)

| Conector | Pines |
| --- | --- |
| J1 | Jack de 5,5 × 2,1 mm, centro positivo. |
| J3 | 1 = M+, 2 = M−. Invierta los dos cables si el movimiento físico queda invertido respecto a la iluminación. |
| J4 / J5 | 1 = señal LDR, 2 = GND. |
| J6 / J7 | 1 = +5 V, 2 = GND, 3 = salida KY-032. |

Seleccione C8 en cerámica X7R de 22 µF y 16 V nominales en 1206, con al menos 10 µF
efectivos a 5 V. Una referencia de partida es el GRM31CZ71C226ME15L.
[Hoja de datos de Murata](https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM31CZ71C226ME15-01.pdf)

El DRV8833 debe ser la variante **PWP** con pad térmico.
Los renders anteriores corresponden a la placa con L293D. La [lista LCSC](BOM/BOM_LCSC.csv)
usa una copia local del catálogo y deja identificada la compra externa o sin cotizar.
La comprobación física del motor, de la fuente y de la altura de los
componentes nuevos en la carcasa sigue pendiente.
