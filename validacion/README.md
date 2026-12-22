# Validación SPICE del seguidor solar

Esta carpeta corresponde a la PCB de la
[versión 2](../README.md#versión-2-control-analógico-en-pcb). La versión 1, en
protoboard, se simuló en [Proteus](../README.md#simulación-en-proteus).

Este informe conserva el punto de partida con L293D. La [revisión 3.2](rev3.2/README.md)
agregó la zona de parada y otra etapa de potencia, la [revisión 4.0](rev4.0/README.md)
simplificó el circuito y la [revisión 4.1](rev4.1/README.md), que es la placa actual, fija
las resistencias para la linterna de un celular y añade ensayos de lazo cerrado.

**Resultado.** La placa de revisión 2.0 pasó 12 de las 14 comprobaciones de seguimiento en ngspice 47. Los dos fallos se producen al volver al equilibrio de las LDR. El arranque y el bloqueo del motor excedieron la corriente nominal del L293D en varios escenarios. El circuito queda pendiente de validación por estos dos hallazgos y por el margen de modo común del LM358 en penumbra.

La simulación parte del [esquemático de KiCad del commit inicial](https://github.com/IPrometheusI/solar-follower/blob/b4e8275/PCB/solar_follower.kicad_sch), SHA-256 `251060572bce740dc79ddf801176eca326f2e6e532bd606d3b74515644f9bee3`. El [listado de conexiones](resultados/conexiones_kicad.csv) se exportó con KiCad CLI 10.0.8 y se cotejó con la [red de la placa en SPICE](placa.inc). Los sentidos A y B se definen por la polaridad eléctrica en J3. El sentido físico del panel depende del cableado y del montaje.

## Seguimiento y finales de carrera

| Condición probada | Resultado |
| --- | --- |
| Más luz en la LDR superior o inferior | Se obtuvieron ambos sentidos, con aproximadamente +6,24 V y −6,24 V entre J3.1 y J3.2 en el caso nominal. |
| KY-DN o KY-UP activo | Cada sensor bloqueó su sentido y permitió salir del límite en el sentido opuesto. |
| KY-DN o KY-UP desconectado | R9 o R8 llevó la entrada correspondiente a nivel bajo y bloqueó su sentido. |
| Ambos finales activos | Se desactivaron ambos mandos. |
| Ambas LDR a 47 kΩ después de un giro | **Falla.** Cada sentido permaneció activo, con +6,24 V o −6,24 V en el motor según el giro anterior. |

La realimentación de R3/R4 y R5/R6 carga también los nodos de las LDR. Con ambas a 47 kΩ y las salidas del LM358 en 0,02 V y 3,50 V, las dos ramas de 492 kΩ inducen entre las entradas una diferencia de aproximadamente 212 mV. El signo cambia con el estado previo. La simulación obtuvo ±212 mV y mantuvo el mando en ambos retornos al equilibrio.

Con la LDR inferior fija en 47 kΩ, el barrido nominal invirtió de A a B al subir la LDR superior a **63,01 kΩ**, y de B a A al bajarla a **36,07 kΩ**. Justo antes de invertir, las entradas LDR diferían en **+78,5 mV** y **−65,1 mV**, respectivamente. Dos combinaciones de desajuste de R1/R2 (±1 %) y de offset del LM358 (±7 mV) conservaron el intervalo en el que el estado depende del giro anterior. [Hoja de datos del LM358](https://www.ti.com/lit/ds/symlink/lm358.pdf)

[Comprobaciones por instante](resultados/pruebas_seguimiento.csv) · [Gráfica de seguimiento](resultados/seguimiento.png) · [Gráfica de histéresis](resultados/histeresis.png) · [Umbrales y desajustes](resultados/umbrales_histeresis.csv)

## Alimentación y motor

Los valores de fuente son escenarios de Thévenin. La resistencia serie representa la impedancia de fuente durante el arranque. La tensión de lógica es el mínimo simulado durante el evento. La tensión y la corriente finales se midieron al cabo de 120 ms.

| Fuente y resistencia serie | Estado del motor | Lógica mín. | Tensión final en J3 | Corriente pico | Corriente final |
| --- | --- | ---: | ---: | ---: | ---: |
| 9 V, 1 Ω | Arranque y giro | 5,00 V | 6,24 V | 0,946 A | 0,264 A |
| 9 V, 1 Ω | Bloqueado, inducido de 4,5 Ω | 5,00 V | 4,22 V | 0,971 A | 0,937 A |
| 9 V, 1 Ω | Bloqueado, inducido de 6 Ω | 5,00 V | 4,68 V | 0,808 A | 0,781 A |
| 9 V, 0,1 Ω | Arranque y giro | 5,00 V | 6,55 V | 1,029 A | 0,276 A |
| 9 V, 0,1 Ω | Bloqueado | 5,00 V | 4,85 V | 1,079 A | 1,079 A |
| 7,5 V, 0,1 Ω | Arranque y giro | 5,00 V | 5,17 V | 0,813 A | 0,218 A |
| 7,5 V, 0,1 Ω | Bloqueado | 5,00 V | 3,83 V | 0,851 A | 0,851 A |
| 7 V, 3 Ω | Arranque y giro | 4,71 V | 3,99 V | 0,626 A | 0,169 A |
| 6,5 V, 6 Ω | Arranque y giro | 3,68 V | 3,01 V | 0,519 A | 0,127 A |

- **Corriente del puente H.** El L293D admite 0,60 A continuos por canal. En el caso de 9 V y 1 Ω, el arranque calculado supera 0,60 A durante unos 3 ms. La especificación de pico de 1,2 A corresponde a un pulso no repetitivo de 100 µs. Con el rotor bloqueado, las dos hipótesis de resistencia de inducido mantuvieron la corriente por encima de 0,60 A hasta el fin de la prueba, con una disipación aproximada de 2,28 a 2,99 W en el par de salidas activas. Las corrientes de sobrecarga cuantifican la demanda del modelo. La respuesta térmica y la protección durante una obstrucción requieren medición. [Hoja de datos de STMicroelectronics](https://www.st.com/resource/en/datasheet/l293d.pdf)
- **Tensión del DG01D.** El proveedor de la lista de materiales indica 6,0 V máximos. Con 9 V y 1 Ω, la tensión final en el motor es 6,24 V. El escenario de 7,5 V con baja impedancia da 5,17 V en marcha y 0,85 A bajo bloqueo. [Ficha de CRCibernética](https://crcibernetica.com/gear-motor-dg01d-2-motors-male-connector/) · [Hoja de datos de DAGU](https://cdn.sparkfun.com/datasheets/Robotics/DG01D.pdf)
- **Margen del regulador.** A 7 V con 3 Ω, la entrada de U5 cae a 4,92 V y el riel de lógica a 4,71 V. A 6,5 V con 6 Ω, el riel baja a 3,68 V, por debajo de los 4,5 V mínimos de las compuertas HCT y de la alimentación lógica del L293D. Las formas de onda en esos intervalos representan el modelo fuera del rango de operación especificado. [LM2940](https://www.ti.com/lit/ds/symlink/lm2940c.pdf) · [SN74HCT04](https://www.ti.com/lit/ds/symlink/sn74hct04.pdf) · [SN74HCT08](https://www.ti.com/lit/ds/symlink/sn74hct08.pdf) · [L293D](https://www.st.com/resource/en/datasheet/l293d.pdf)
- **Batería invertida.** Con −9 V en J1, el modelo de D2 limita la corriente inversa a unos 10 µA y el riel de 5 V queda cerca de cero. El riel VBAT queda en −1,27 V en ese punto DC por la interacción de las fugas y los diodos de rueda libre modelados. La magnitud depende de fugas y temperatura. La tensión inversa admisible en C6 queda pendiente de verificar. [Barrido](resultados/polaridad.dat) · [Hoja de datos de D2](https://www.st.com/resource/en/datasheet/1n5819.pdf)

[Tabla completa de alimentación](resultados/pruebas_alimentacion.csv) · [Gráfica de arranque y caída de tensión](resultados/alimentacion.png)

## Modo común del LM358 en penumbra

El LM358P admite entradas hasta aproximadamente 3,5 V a 25 °C con 5 V de alimentación. El máximo especificado a lo largo del rango de temperatura comercial es aproximadamente 3,0 V. En el barrido modelado, cuando las resistencias de las LDR subieron a **146 kΩ y 233 kΩ**, las dos entradas de U1B superaron el límite de 25 °C. El valor en kΩ depende del desequilibrio aplicado al barrido. Texas Instruments indica que la salida puede tomar cualquiera de los dos niveles cuando ambas entradas superan el límite superior. La gráfica de seguimiento corresponde a resistencias más bajas, dentro del margen del modelo nominal. [Barrido de entradas](resultados/modo_comun.dat) · [Hoja de datos del LM358](https://www.ti.com/lit/ds/symlink/lm358.pdf) · [Guía de aplicación de TI](https://www.ti.com/lit/an/sloa277b/sloa277b.pdf)

## Modelos y reproducción

- [LM358 y lógica](modelos.lib). Modelo comportamental con saturación, corriente de polarización y respuesta aproximada del LM358. La conmutación interna de las HCT se aproxima a 1,4 V. Los KY-032 se representan como salidas activas en bajo con conexión o desconexión y un consumo supuesto de 20 mA por módulo. La prueba verifica niveles sostenidos. La latencia y la detección óptica de los finales requieren pruebas físicas. [KY-032 de Joy-IT](https://sensorkit.joy-it.net/en/sensors/ky-032)
- [Regulador y desacoplo](parametros.inc). Se supusieron 0,20 V de caída del LDO, 0,15 Ω de ESR en C6 y 0,30 Ω en C7. TI especifica para C7 un mínimo de 22 µF y ESR entre 0,10 y 1 Ω a lo largo del rango de trabajo. La estabilidad del lazo queda pendiente de verificar con el condensador elegido. El [análisis automático](resultados/automatico/resumen.json) guarda dos barridos de impedancia con ESR y ESL genéricas y una estimación de irrupción con arranque suave supuesto. [Hoja de datos del LM2940](https://www.ti.com/lit/ds/symlink/lm2940c.pdf)
- [Puente y motor](modelos.lib). Las caídas típicas del L293D se ajustaron a 1,4 V en el lado alto y 1,2 V en el lado bajo a 0,60 A. El DG01D usa 4,5 Ω como hipótesis y 6 Ω como sensibilidad, porque el proveedor indica 1 A en bloqueo sin indicar la tensión de ensayo. Se supusieron 0,5 mH y 15 ms para la evolución de la fuerza contraelectromotriz. El modelo se ajustó a 190 mA sin carga a 4,5 V. Los resultados dependen de la resistencia, la inductancia, la carga del panel y la impedancia real de la batería. El tiempo de arranque, el par y la temperatura quedan pendientes de medir. [L293D](https://www.st.com/resource/en/datasheet/l293d.pdf) · [DG01D](https://cdn.sparkfun.com/datasheets/Robotics/DG01D.pdf) · [Corriente de bloqueo indicada por el proveedor](https://crcibernetica.com/gear-motor-dg01d-2-motors-male-connector/)

Con Python 3 y ngspice, directamente desde esta carpeta:

```sh
python3 simular.py
```

Para regenerar las gráficas con Gnuplot:

```sh
gnuplot graficas.gp
```

Los CSV resumen las comprobaciones y los archivos `.dat` contienen las series con nombres de columnas. Los cinco bancos principales se pueden ejecutar también por separado con `ngspice -n -b nombre.cir` desde esta carpeta. El script completa la ejecución aunque el CSV registre un fallo del circuito.
