# Validación SPICE · revisión 4.1 (linterna de celular)

El seguidor se prueba en interiores con la linterna de un celular. La revisión 4.1
fija las resistencias para esas condiciones y añade R12 en serie con el motor.
Este banco comprueba los valores definitivos en ngspice 47 sobre el
[esquemático de la revisión 4.1](../../PCB/solar_follower.kicad_sch).

**Resultado.** Cumple todas las comprobaciones: 30 de 30 componentes coinciden
entre KiCad y SPICE, **42 de 42** en seguimiento, **864 de 864** en lazo cerrado
con linterna, 36 de 36 en finales de carrera y 24 de 24 con LDR desparejas. Todo
es simulación; falta comprobarlo con la placa armada.

## Valores definitivos

| Resistencia | Valor | Función |
| --- | --- | --- |
| R1, R2, R10, R11 | 1,8 kΩ, 1 % | Divisores de las LDR |
| R3, R5 | 47 kΩ, 1 % | Zona muerta |
| R4, R6 | 620 kΩ, 1 % | Zona muerta |
| R8, R9 | 10 kΩ, 1 % | Pull-up del LM393 |
| R7 | 1 kΩ, 1 % | LED de encendido |
| R12 | 10 Ω, 2 W | En serie con el motor |

[`seleccion.py`](seleccion.py) los elige con una regla fija entre 24 combinaciones
de R1, R3 y R12, cada una en 384 condiciones: dos linternas (15 y 31,5 cd), 15 a 30 cm,
20 a 300 lx de luz ambiente, y los extremos de inercia, fricción, pila y LDR.

1. Ninguna oscilación con R12 = 10 Ω.
2. Como margen, oscilación en menos del 1 % de los casos con R12 = 8,2 Ω.
3. Zona muerta de al menos 150 mV.
4. De las que quedan, la de menor error máximo.

Los vecinos de 1,5 y 2,2 kΩ quedan a cerca de 1° del elegido, así que el resultado
no depende de un ajuste fino. [Barrido completo](resultados/seleccion.csv)

## Lazo cerrado con linterna

[`lazo.cir`](lazo.cir) une la placa con un modelo del montaje: linterna de 31,5 cd,
sombra de las aletas de 8 mm, respuesta de las LDR (20 y 30 ms), motor, fricción e
inercia del panel. La linterna salta a +20°, −20° y +5°, y se mide el ángulo final.

| Distancia | Luz ambiente | Error mediano | Error máximo |
| ---: | ---: | ---: | ---: |
| 15 cm | 20 lx | 1,4° | 5,3° |
| 15 cm | 100 lx | 1,6° | 5,9° |
| 15 cm | 300 lx | 1,7° | 8,4° |
| 20 cm | 20 lx | 1,8° | 6,5° |
| 20 cm | 100 lx | 1,7° | 8,1° |
| 20 cm | 300 lx | 2,6° | 11,6° |
| 30 cm | 20 lx | 2,4° | 8,3° |
| 30 cm | 100 lx | 6,1° | 14,1° |

- El panel no oscila en ningún caso.
- **Use la linterna a 20 cm o menos.** A 30 cm hace falta un cuarto con poca luz;
  30 cm con 300 lx queda fuera de lo comprobado.
- Con la linterna apagada, el motor no se mueve entre 20 y 500 lx, aunque una LDR
  tenga un 25 % más de resistencia que la otra.
- Los KY-032 deben calibrarse para disparar a **22°**. Por inercia el panel llega
  hasta 34,3°, sin tocar el tope mecánico de 40°.

[Lazo cerrado](resultados/lazo.csv) · [Finales de carrera](resultados/finales_de_carrera.csv) ·
[LDR desparejas](resultados/ldr_desparejas.csv)

## Zona muerta y modo común

Los desajustes combinan resistencias al 1 % y ±28 mV en la entrada del LM393
(offset máximo más corriente de polarización en 47 kΩ).

| Caso | Giro A | Giro B | Entrada máxima | Margen de modo común |
| --- | ---: | ---: | ---: | ---: |
| Nominal | −245 mV | +228 mV | 2,68 V | 0,32 V |
| Desajuste 1 | −210 mV | +261 mV | 2,68 V | 0,32 V |
| Desajuste 2 | −280 mV | +196 mV | 2,68 V | 0,32 V |

[Umbrales](resultados/zona_muerta.csv) · [Modo común](resultados/modo_comun.csv) ·
[Seguimiento por instante](resultados/seguimiento.csv)

## Alimentación y motor

| Fuente | Rotor | Lógica mín. | Motor | Corriente | Potencia en R12 |
| --- | --- | ---: | ---: | ---: | ---: |
| Pila 9 V, 1 Ω | libre | 5,00 V | 4,21 V | 0,18 A | 0,3 W |
| Pila 9 V, 1 Ω | bloqueado | 5,00 V | 1,68 V | 0,37 A | 1,4 W |
| Pila nueva 9,6 V, 1 Ω | libre | 5,00 V | 4,59 V | 0,19 A | 0,4 W |
| Adaptador 9 V, 0,18 Ω | libre | 5,00 V | 4,34 V | 0,18 A | 0,3 W |
| Adaptador 9 V, 0,18 Ω | bloqueado | 5,00 V | 1,78 V | 0,40 A | 1,6 W |
| Adaptador 12 V, 0,18 Ω | bloqueado | 5,00 V | 2,59 V | 0,58 A | **3,3 W** |
| Pila agotada 7 V, 3 Ω | libre | 3,54 V | 2,67 V | 0,11 A | 0,1 W |

Con 9 V, el motor bloqueado queda por debajo de los 0,6 A continuos del L293D y R12
dentro de sus 2 W. Con 12 V, R12 se sobrecarga: **use solo 9 V**.
[Potencia](resultados/potencia.csv) · [Polaridad invertida](resultados/polaridad.csv)

## Supuestos del modelo

- **Linterna:** 31,5 cd, medidos en un celular por
  [Campione et al. (2024)](https://doi.org/10.1088/1361-6404/ad6e44). Otro celular puede dar más o menos luz.
- **LDR GL5528:** 8 a 20 kΩ a 10 lx y γ = 0,7. El fabricante especifica γ entre 10 y 100 lx;
  por encima es una extrapolación.
- **Panel:** inercia de 1,5·10⁻⁴ kg·m² calculada de los STL en PLA macizo, más una
  estimación del rotor. Se barre de 2 a 6·10⁻⁴ kg·m².
- **Fricción:** 0,0735 y 0,097 N·m, equivalentes a los 190 y 250 mA sin carga del DG01D. Un
  motor con fricción menor que la especificada podría oscilar.

## Reproducción

Con Python 3, ngspice, KiCad y un compilador de C, desde esta carpeta:

```sh
python3 revalidar.py   # cerca de 1 minuto; termina con error si algo no cumple
python3 seleccion.py   # cerca de 30 segundos
```

`revalidar.py` exporta la netlist de KiCad y la compara con [`placa.inc`](placa.inc) y
[`parametros.inc`](parametros.inc) antes de simular. Los modelos comunes están en
[`../modelos.lib`](../modelos.lib) y [`modelos_rev4.lib`](modelos_rev4.lib).
