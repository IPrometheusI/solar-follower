<div align="center">

# Solar Follower

Seguidor solar de un eje que orienta un panel hacia la luz sin microcontrolador.
El repositorio reúne dos versiones del proyecto.

![KiCad](https://img.shields.io/badge/KiCad-PCB%20rev.%204.1-314CB0?logo=kicad&logoColor=white)
![ngspice](https://img.shields.io/badge/ngspice-simulaci%C3%B3n-e16737)
![Autodesk Fusion](https://img.shields.io/badge/Fusion-dise%C3%B1o%203D-0696D7?logo=autodesk&logoColor=white)
![Control](https://img.shields.io/badge/control-sin%20microcontrolador-1f6feb)
![Estado](https://img.shields.io/badge/estado-v1%20construida%20%C2%B7%20v2%20simulada-yellow)

<table>
  <tr>
    <th align="center" width="50%">Versión 1</th>
    <th align="center" width="50%">Versión 2 (actual)</th>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/Maqueta0.jpg" alt="Maqueta física de la versión 1 sobre la mesa del laboratorio" width="420"><br>
      <sub>Compuertas lógicas, protoboard y maqueta hecha a mano</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/ensamble_fusion.png" alt="Ensamble 3D de la versión 2 con el panel y la PCB dentro de la carcasa" width="420"><br>
      <sub>Control analógico, PCB y carcasa diseñada en 3D</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="#versión-1-prototipo-en-protoboard"><b>Ver versión 1</b></a> ·
      <a href="Panel_Solar_Omega.pdf">Paper</a> ·
      <a href="Solar_Omega.pdsprj">Proteus</a>
    </td>
    <td align="center" width="50%">
      <a href="#versión-2-control-analógico-en-pcb"><b>Ver versión 2</b></a> ·
      <a href="Panel_Solar_Omega_v2.pdf">Paper</a> ·
      <a href="PCB/README.md">PCB</a> ·
      <a href="3D/README.md">Diseño 3D</a>
    </td>
  </tr>
</table>

</div>

## Principio de funcionamiento

Las dos versiones siguen la luz de la misma manera:

1. Dos fotoresistencias, una en cada extremo del panel, miden la iluminación.
2. Dos comparadores determinan cuál de ellas recibe más luz.
3. Un puente H L293D gira el motor DC hacia ese lado y lo detiene al equilibrarse
   las mediciones.
4. Dos sensores infrarrojos KY-032 actúan como finales de carrera y bloquean el
   giro en los extremos del recorrido.

Lo que cambia es cómo se conectan los comparadores y los finales de carrera con
el puente H, y cómo está construido el equipo.

## Diferencias entre versiones

| | Versión 1 | Versión 2 |
| --- | --- | --- |
| Control | Analógico y digital: comparadores y compuertas NOT y AND | Analógico, sin compuertas lógicas |
| Comparador | LM358P | LM393 |
| Finales de carrera | Compuertas AND sobre los habilitadores del L293D | Diodos 1N4148 sobre las entradas del L293D |
| Parada con luz pareja | Divisor de tensión de 2 V en la entrada del comparador | Zona muerta de ≈ ±0,24 V |
| Montaje del circuito | Protoboard | PCB de 76,5 × 48 mm, componentes through-hole |
| Mecánica | Maqueta de acrílico cortado a láser, ensamblada a mano | Carcasa y soportes para impresión 3D, diseñados en Autodesk Fusion |
| Motor | GM25-370CA | DG01D |
| Alimentación | Fuente de laboratorio | Pila o adaptador de 9 V |
| Simulación | Proteus | ngspice |
| Estado | Construida y probada | Diseñada y simulada; falta probarla en físico |
| Documentación | [Paper](Panel_Solar_Omega.pdf) | [Paper](Panel_Solar_Omega_v2.pdf), [PCB](PCB/README.md), [3D](3D/README.md) y [validación](validacion/rev4.1/README.md) |

## Versión 1: prototipo en protoboard

Es el diseño original y el que describe el [paper](Panel_Solar_Omega.pdf). Las
salidas de los comparadores pasan por una etapa de lógica combinacional, obtenida
de una tabla de verdad, que decide el sentido de giro.

### Arquitectura

<p align="center">
  <img src="docs/images/BLOCK2.png" alt="Diagrama de bloques de la versión 1" width="470"><br>
  <sub>Flujo de información desde las fotoresistencias hasta el motor.</sub>
</p>

### Circuito

Cada salida de los comparadores entra a una compuerta NOT. Una compuerta AND la
combina con el sensor KY-032 de ese lado y activa el habilitador correspondiente
del L293D.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/Control_Digital.png" alt="Etapa de control con compuertas NOT y AND" width="390"><br>
      <sub>Lógica de control con compuertas NOT y AND</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/Schematic.png" alt="Esquemático completo de la versión 1 en Proteus" width="390"><br>
      <sub>Esquemático completo en Proteus</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/images/Circuito.jpg" alt="Circuito de la versión 1 montado en protoboard" width="720"><br>
  <sub>Circuito montado en protoboard.</sub>
</p>

### Maqueta

La base y los soportes se cortaron a láser en acrílico con las dimensiones de
estos bocetos y se ensamblaron a mano.

<table>
  <tr>
    <td align="center" width="34%">
      <img src="docs/images/Maqueta1.jpg" alt="Boceto general de la maqueta" width="270"><br>
      <sub>Diseño general</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/Maqueta2.jpg" alt="Dimensiones de los soportes" width="270"><br>
      <sub>Soportes</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/Maqueta4.jpg" alt="Dimensiones de la base" width="270"><br>
      <sub>Base</sub>
    </td>
  </tr>
</table>

### Simulación en Proteus

Abra [`Solar_Omega.pdsprj`](Solar_Omega.pdsprj) en Proteus Design Suite y use los
controles de luminosidad y los sensores digitales para reproducir estos casos:

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/up_fdr.png" alt="Prueba del fotoresistor superior" width="390"><br>
      <sub>Mayor iluminación en el sensor superior</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/dn_fdr.png" alt="Prueba del fotoresistor inferior" width="390"><br>
      <sub>Mayor iluminación en el sensor inferior</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/both.png" alt="Prueba con igual iluminación" width="390"><br>
      <sub>Iluminación equilibrada: motor detenido</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/kydn.png" alt="Prueba del final de carrera" width="390"><br>
      <sub>Bloqueo mediante el sensor KY-DOWN</sub>
    </td>
  </tr>
</table>

### Paper

[`Panel_Solar_Omega.pdf`](Panel_Solar_Omega.pdf) documenta solo la versión 1:
marco teórico, tabla de verdad, diseño electrónico, pruebas de simulación y
construcción de la maqueta.

## Versión 2: control analógico en PCB

Es un rediseño completo de la electrónica y la mecánica, descrito en su propio
[paper](Panel_Solar_Omega_v2.pdf). Los detalles de cada parte están en las carpetas
[`PCB`](PCB/README.md), [`3D`](3D/README.md) y [`validacion`](validacion/README.md).

### Circuito y PCB

Las salidas del LM393 van directo a las entradas del L293D, sin compuertas
lógicas. Una red de resistencias crea la zona muerta que frena el motor con luz
pareja, y dos diodos permiten que cada KY-032 bloquee su sentido de giro. Un
L7805 genera los 5 V.

<p align="center">
  <img src="docs/images/pcb_rev4_kicad.png" alt="Vista 3D de la PCB rev. 4.1 con sus componentes y conectores" width="620"><br>
  <sub>PCB rev. 4.1 en KiCad.</sub>
</p>

La placa actual es la **revisión 4.1**, con las resistencias definidas para probar
el seguidor en interiores con la linterna de un celular. Las revisiones 2.0 y 3.2
fueron pasos previos de esta misma versión y todavía usaban compuertas lógicas.

- [Documentación de la PCB](PCB/README.md)
- [Esquemático en PDF](PCB/docs/esquematico.pdf)
- [Gerbers para fabricar](PCB/fabricacion/README.md)
- [Lista de compra](PCB/BOM/BOM_LCSC.csv)

### Diseño 3D

El [ensamble en Autodesk Fusion](3D/README.md) integra la carcasa, la PCB, el
panel, el motorreductor y los finales de carrera, con un recorrido de ±40°. La
carpeta incluye el archivo nativo, los STEP, los STL y las instrucciones de
impresión y armado.

### Validación en ngspice

La revisión 4.1 pasó en [ngspice](validacion/rev4.1/README.md) las 42 comprobaciones
de seguimiento y las 864 de lazo cerrado con linterna, sin oscilaciones. La linterna
debe estar a 20 cm o menos; a 30 cm hace falta un cuarto con poca luz. Quedan por
comprobar en físico el sentido de giro, la calibración de los KY-032 a 22° y la
altura del regulador bajo la tapa.

### Paper

[`Panel_Solar_Omega_v2.pdf`](Panel_Solar_Omega_v2.pdf) documenta solo la versión 2:
circuito, elección de las resistencias, PCB, diseño mecánico y resultados en ngspice
con la linterna de un celular.

## Estructura del repositorio

| Ruta | Versión | Contenido |
| --- | --- | --- |
| [`Panel_Solar_Omega.pdf`](Panel_Solar_Omega.pdf) | 1 | Paper |
| [`Solar_Omega.pdsprj`](Solar_Omega.pdsprj) | 1 | Simulación en Proteus |
| [`Panel_Solar_Omega_v2.pdf`](Panel_Solar_Omega_v2.pdf) | 2 | Paper |
| [`PCB/`](PCB/README.md) | 2 | Proyecto de KiCad, lista de materiales y archivos de fabricación |
| [`3D/`](3D/README.md) | 2 | Diseño mecánico y piezas para imprimir |
| [`validacion/`](validacion/README.md) | 2 | Simulaciones en ngspice de cada revisión de la PCB |
| `docs/images/` | 1 y 2 | Imágenes de este README |

## Autores

- Maickol A. Fernández Obando — Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.
- Yerbis Vargas Morales — Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.

## Licencia

Este trabajo se distribuye bajo los términos indicados en [LICENSE](LICENSE).
