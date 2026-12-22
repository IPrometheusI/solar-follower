# Validación SPICE · revisión 4.0 (simplificada)

> La placa actual es la [revisión 4.1](../rev4.1/README.md). Este informe conserva los
> resultados de la 4.0.

La revisión 4.0 reemplaza el LM358, las compuertas 74HCT, el DRV8833 y la fuente
conmutada de la [revisión 3.2](../rev3.2/README.md) por un LM393 de colector
abierto, una AND de diodos para los finales de carrera, el L293D y un L7805. Este
banco repite en ngspice 47 los mismos ensayos de seguimiento de la 3.2 sobre el
[esquemático de la revisión 4.0](https://github.com/IPrometheusI/solar-follower/blob/ed685e2/PCB/solar_follower.kicad_sch).

**Resultado.** El circuito pasó **42 de 42 comprobaciones de seguimiento**,
mantuvo la zona muerta de ±0,12 V de la revisión 3.2, conservó el modo común del
comparador con 0,48 V de margen y alimentó la lógica a 5,00 V con una pila de
9 V durante el arranque y el bloqueo del motor.

## Seguimiento y finales de carrera

Se usan los 14 instantes de la revisión 3.2 en tres combinaciones: valores
nominales y dos desajustes de la red (resistencias al 1 % y ±9 mV de offset del
LM393). Cambian las expectativas de los tres casos con un KY-032 desconectado:
en la revisión 4.0 un sensor desconectado deja de bloquear, igual que en la
maqueta de la versión 1.

| Condición | Resultado |
| --- | --- |
| Más luz en la LDR superior o inferior | Giro A o B con ±5,8 V en J3. |
| KY_DN o KY_UP activo | Bloquea su sentido y permite salir del extremo en el opuesto. |
| Retorno al equilibrio desde ambos sentidos | Las dos entradas del L293D quedan en 1 y el motor frena. |
| Entrada en bajo forzada por un KY-032 | ≤ 1,0 V en IN1/IN2, por debajo del VIL máximo del L293D (1,5 V). |
| KY-032 desconectado | No bloquea (comportamiento esperado de la AND de diodos). |

[Comprobaciones por instante](resultados/seguimiento.csv)

## Zona muerta

Con la LDR inferior fija en 78,6 kΩ, el barrido de la superior cambió de estado
en estas diferencias de tensión entre las LDR:

| Caso | Hacia freno / giro |
| --- | --- |
| Nominal | −121 mV y +118 mV |
| Desajuste 1 | −110 mV y +129 mV |
| Desajuste 2 | −133 mV y +106 mV |

Es la misma zona de parada simulada en la revisión 3.2.
[Umbrales](resultados/zona_muerta.csv)

## Modo común del LM393

Con ambas LDR barridas de luz a oscuridad (hasta 15 MΩ), la entrada más alta del
comparador llegó a **2,52 V**, con **0,48 V** de margen respecto a `VCC − 2 V`
(límite del LM393 en todo el rango de temperatura).
[Margen](resultados/modo_comun.csv)

## Alimentación y motor

Fuente de Thévenin en J1. Valores al cabo de 300 ms.

| Fuente | Rotor | VBAT mín. | Lógica mín. | Motor | Corriente |
| --- | --- | ---: | ---: | ---: | ---: |
| Pila 9 V, 1 Ω | libre | 7,11 V | 5,00 V | 5,79 V | 0,24 A |
| Pila 9 V, 1 Ω | bloqueado | 7,04 V | 5,00 V | 3,96 V | 0,88 A |
| Pila nueva 9,6 V, 1 Ω | libre | 7,63 V | 5,00 V | 6,32 V | 0,27 A |
| Adaptador 9 V, 0,18 Ω | libre | 7,81 V | 5,00 V | 6,03 V | 0,25 A |
| Adaptador 9 V, 0,18 Ω | bloqueado | 7,79 V | 5,00 V | 4,49 V | 1,00 A |
| Pila agotada 7 V, 3 Ω | libre | 4,61 V | 2,90 V | 3,61 V | 0,15 A |

- Con una pila de 9 V el motor DG01D trabaja en ≈ 5,8 V; con la pila recién
  comprada llega a 6,3 V, algo por encima de sus 6 V máximos.
- El bloqueo del motor llega a 0,9–1,0 A: dentro del pico del L293D (1,2 A) pero
  por encima de su corriente continua (0,6 A). El L293D tiene protección térmica.
- Con la pila agotada (7 V y 3 Ω) el L7805 deja de regular. Es el aviso de que
  hay que cambiarla.
- Con la entrada invertida (−9 V), D2 bloquea: la corriente es despreciable y la
  lógica queda en 0 V.

[Potencia](resultados/potencia.csv) · [Polaridad](resultados/polaridad.csv)

## Modelos y reproducción

Los modelos del motor DG01D, del medio puente L293D y del KY-032 son los de
[`../modelos.lib`](../modelos.lib). Los del LM393, el L7805 y los diodos están en
[`modelos_rev4.lib`](modelos_rev4.lib), y la red de la placa en
[`placa.inc`](placa.inc). Son modelos de comportamiento: sirven para comprobar
la lógica, los umbrales y los niveles de alimentación, no la disipación ni los
transitorios finos, que quedan para el prototipo.

Ejecute desde esta carpeta con Python 3 y ngspice:

```sh
python3 revalidar.py
```
