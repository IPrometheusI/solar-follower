# Revalidación SPICE · revisión 3.2

Estos resultados corresponden a la versión inicial de la revisión 3.2 con
TSR 2-2450 y MCP100. El [proyecto de PCB](../../PCB/README.md#alimentación)
documenta la comprobación posterior con los sustitutos disponibles en LCSC.

La revisión pasó **42 de 42 comprobaciones de seguimiento**. Recuperó la
parada al igualar las LDR desde ambos sentidos, conservó los finales de
carrera y limitó la corriente del puente en los ensayos nominales de
arranque y bloqueo.

![Parada en equilibrio y corriente del motor](resultados/revalidacion.png)

## Cambios probados

- R4 y R6 se conectan a +5 V con 620 kΩ. Las dos resistencias de 82 kΩ en
  paralelo con las LDR limitan el modo común. El retorno al equilibrio
  apaga ambos mandos y las dos entradas del DRV8833 quedan en alto para
  aplicar freno.
- El puente DRV8833PWP usa una resistencia de medida de 0,22 Ω y 0,5 W. TI
  especifica un umbral de 160–240 mV, con 200 mV típicos. Con el 1 % del
  shunt, el intervalo calculado es **0,72–1,10 A**, con **0,91 A** nominales.
  [Hoja de datos del DRV8833](https://www.ti.com/lit/ds/symlink/drv8833.pdf)
- El TSR 2-2450 alimenta el motor a 5 V. Una ferrita alimenta el riel lógico
  derivado. Q1 lleva la corriente del convertidor y SW1 mueve su puerta.
  El supervisor MCP100-475 habilita el puente después de estabilizar la
  alimentación lógica. [TSR 2-2450](https://www.tracopower.com/int/model/tsr-2-2450) · [MCP100](https://www.microchip.com/en-us/product/MCP100)

## Resultados

| Prueba | Resultado |
| --- | --- |
| 14 casos de seguimiento en cada una de tres combinaciones | 42/42. Incluye retorno al equilibrio desde ambos sentidos, ambos finales de carrera y desconexión de sensores. |
| Barrido de una LDR con la otra en 78,57 kΩ | Parada nominal entre aproximadamente −121 mV y +117 mV de diferencia medida. Las dos combinaciones de tolerancias y offset conservan al menos 106 mV hacia el lado más estrecho. |
| Modo común en penumbra, LDR de hasta 10 MΩ y 15 MΩ | Máxima entrada de 2,52 V. Margen mínimo simulado de 0,476 V respecto a `VCC − 2 V`. |
| 9 V, 1 Ω de fuente y arranque normal | 0,909 A pico en el motor. En marcha, 4,87 V y 0,206 A. El riel de lógica se mantuvo por encima de 4,96 V. |
| 9 V, 1 Ω de fuente y rotor bloqueado | 0,910 A sostenidos en el modelo nominal. Los escenarios de umbral bajo y alto dieron 0,724 A y 0,977 A. |
| Encendido por SW1 con orden de giro presente | El supervisor habilitó el puente unos 351 ms después de accionar SW1 en el modelo nominal. |
| Fuentes débiles de 7 V / 3 Ω y 6,5 V / 6 Ω | La entrada del buck cayó por debajo de 6,5 V. El puente quedó deshabilitado al final del ensayo. Las formas de onda son aproximaciones fuera del rango garantizado del convertidor. |

[Seguimiento](resultados/seguimiento.csv) · [Umbrales](resultados/umbrales.csv) · [Modo común](resultados/modo_comun.csv) · [Potencia](resultados/potencia.csv) · [Protección y encendido](resultados/proteccion.csv)

El banco de polaridad inversa calculó 10 µA de fuga con −9 V y un riel lógico
cercano a cero. El riel VBAT quedó alrededor de −1 V en el modelo. El nivel
real en C6 depende de las fugas y las protecciones internas y requiere
medición. También quedan pendientes en banco la corriente durante los
pulsos individuales de limitación, la temperatura y el tiempo que el motor
tolera un bloqueo. El límite de corriente puede mantenerse mientras dure
la obstrucción.

## KiCad y reproducción

El [esquemático](../../PCB/solar_follower.kicad_sch) y la [PCB](../../PCB/solar_follower.kicad_pcb)
se cotejaron por [conectividad](resultados/conexiones_kicad.csv) y paridad.
El ERC informa un aviso por el pin BISEN conectado a GND en el puente
inactivo. El DRC dio **cero errores y cero conexiones pendientes**. Conserva los avisos de biblioteca del jack y de la bornera
por sus recortes intencionales de serigrafía.

El modelo del motor usa el mismo ajuste de la prueba inicial. El puente y
el buck se representan con modelos promediados. Las formas de onda sirven
para evaluar el mando, el régimen de corriente y la caída de alimentación.
Las oscilaciones de conmutación, la estabilidad del buck y la disipación
térmica necesitan medición.

Ejecute desde esta carpeta con Python 3 y ngspice. Gnuplot regenera la figura.

```sh
python3 revalidar.py
gnuplot graficas.gp
```
