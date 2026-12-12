<div align="center">

# Solar Follower

Sistema de seguimiento solar de un eje con control analógico y digital,
simulado en Proteus y validado mediante una maqueta física.

![Proteus](https://img.shields.io/badge/simulación-Proteus-1f6feb)
![Control](https://img.shields.io/badge/control-analógico%20%2B%20digital-e16737)
![Estado](https://img.shields.io/badge/estado-completado-success)

<img src="docs/images/Maqueta0.jpg" alt="Maqueta final del seguidor solar" width="820">

**[Leer el paper](Panel_Solar_Omega.pdf)** ·
**[Abrir la simulación de Proteus](Solar_Omega.pdsprj)**

</div>

## Descripción

Este proyecto desarrolla un sistema capaz de orientar automáticamente un panel
solar hacia la fuente de mayor luminosidad. Dos fotoresistencias detectan el
desequilibrio de luz, una etapa de comparación convierte esa diferencia en
señales lógicas y un puente H L293D controla la dirección de giro del motor.

Dos sensores infrarrojos KY-032 funcionan como finales de carrera y detienen el
movimiento cuando el panel alcanza alguno de sus límites mecánicos. El sistema
combina procesamiento analógico, lógica combinacional y accionamiento de
potencia sin depender de un microcontrolador.

## Funcionamiento

1. Las fotoresistencias miden la iluminación recibida en ambos extremos.
2. Los comparadores determinan cuál sensor recibe más luz.
3. La lógica digital selecciona la dirección de movimiento.
4. El L293D acciona el motor DC hasta equilibrar ambas mediciones.
5. Los sensores KY-032 bloquean el movimiento en los extremos del recorrido.

## Arquitectura de control

<p align="center">
  <img src="docs/images/BLOCK2.png" alt="Diagrama de bloques del seguidor solar" width="470"><br>
  <sub>Flujo de información desde las fotoresistencias hasta el motor.</sub>
</p>

## Diseño electrónico

La [PCB de revisión 3.2](PCB/README.md) amplía el diseño original con una zona de parada,
accionamiento limitado en corriente y [revalidación en ngspice](validacion/rev3.2/README.md).

El circuito fue diseñado y simulado en Proteus. La etapa lógica combina las
salidas de los comparadores con los sensores de fin de carrera antes de
habilitar el puente H.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/Control_Digital.png" alt="Control digital del sistema" width="390"><br>
      <sub>Lógica digital de control</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/Schematic.png" alt="Esquemático completo en Proteus" width="390"><br>
      <sub>Esquemático completo en Proteus</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/images/Circuito.jpg" alt="Implementación física del circuito" width="720"><br>
  <sub>Implementación física del circuito de control y accionamiento.</sub>
</p>

## Diseño mecánico

La maqueta utiliza una base y soportes fabricados a partir de las dimensiones
definidas durante el diseño. El conjunto permite variar el ángulo del panel
mediante un motorreductor DC.

<table>
  <tr>
    <td align="center" width="34%">
      <img src="docs/images/Maqueta1.jpg" alt="Diseño general de la maqueta" width="270"><br>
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

## Validación en Proteus

La simulación contempla los dos sentidos de giro, el equilibrio de iluminación
y el bloqueo producido por un sensor de fin de carrera.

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

## Simulación

La simulación completa se encuentra en
[`Solar_Omega.pdsprj`](Solar_Omega.pdsprj). Para ejecutarla, abra el archivo en
Proteus Design Suite y utilice los controles de luminosidad y los sensores
digitales para reproducir los distintos estados del sistema.

## Paper

El informe técnico compilado está disponible en
[`Panel_Solar_Omega.pdf`](Panel_Solar_Omega.pdf). Incluye el marco teórico, la
tabla de verdad, el diseño electrónico, las pruebas de simulación y la
construcción de la maqueta.

## Autores

- Maickol A. Fernández Obando — Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.
- Yerbis Vargas Morales — Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.

## Licencia

Este trabajo se distribuye bajo los términos indicados en [LICENSE](LICENSE).
