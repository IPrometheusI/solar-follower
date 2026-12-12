# PCB del seguidor solar

Proyecto KiCad 10 de la placa de control y accionamiento del seguidor solar,
derivado de la simulación [`Solar_Omega.pdsprj`](../Solar_Omega.pdsprj).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/render_3d_top.png" alt="Cara superior de la PCB" width="420"><br>
      <sub>Cara superior: logo del TEC y autores</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/render_3d_bottom.png" alt="Cara inferior de la PCB" width="420"><br>
      <sub>Cara inferior: ecuaciones del circuito</sub>
    </td>
  </tr>
</table>

## Características

- Placa de 76,5 × 48 mm, dos capas, con componentes through-hole (DIP y axiales)
  fáciles de soldar a mano.
- Entrada de batería por barrel jack de 5,5/2,1 mm (centro positivo) en el borde
  izquierdo; use un clip de batería de 9 V con plug de 5,5/2,1 mm.
- Bornera de tornillo de paso 3,5 mm para el motor (Phoenix PT 1,5 o equivalentes
  KF350/DG350), con la entrada del cable hacia el borde de la placa.
- Alimentación con una batería de 9 V, interruptor de encendido y regulador de
  5 V incorporados.
- Planos de GND en ambas caras y tres agujeros de montaje M3 (la esquina
  superior izquierda la ocupa el jack).
- Pistas de 0.35 mm para señal, 0.8 mm para +5 V/GND y 1.0 mm para el motor.
- DRC sin violaciones ni conexiones pendientes, coherente con el esquemático.

## Alimentación

```
Batería 9 V ─ J1 (jack) ─ SW1 (ON/OFF) ─ D2 1N5819 ─┬─ VBAT ─ L293D VS (motor)
                                             └─ U5 LM2940-5.0 ─ +5 V ─ lógica, LDR, KY-032
```

- **D2 (Schottky 1N5819)** protege contra la batería conectada al revés y solo
  cae ~0,4 V. El motor recibe `VBAT − 0,4 V`, menos la caída propia del L293D
  (~2,6 V entre ambas ramas del puente).
- **U5 es un LDO LM2940CT-5.0** (caída de ~0,5 V): mantiene 5 V aunque la
  batería baje a ~6 V cuando arranca el motor. Un LM7805 es intercambiable pin a
  pin, pero deja de regular por debajo de ~7 V.
- **C6 (100 µF)** en VBAT absorbe los picos del motor y C7 (47 µF) estabiliza la
  salida del LDO, como pide su hoja de datos (≥ 22 µF).

## Serigrafía

- **Cara superior:** logo del Tecnológico de Costa Rica (el mismo trazado vectorial
  de `MUX7/PCB_KiCad/scripts/logo_tec.json`), nombre de los autores e
  identificación de cada pin de los conectores.
- **Cara inferior:** ecuaciones que gobiernan el circuito: alimentación,
  divisores de las LDR, comparadores con histéresis y la lógica de las salidas
  del L293D.

## Contenido

| Ruta | Descripción |
| --- | --- |
| `solar_follower.kicad_pro` | Proyecto KiCad (abrir este archivo) |
| `solar_follower.kicad_sch` | Esquemático |
| `solar_follower.kicad_pcb` | Diseño de la placa |
| `fabricacion/solar_follower_gerbers.zip` | Gerber + taladros listos para enviar al fabricante |
| `BOM/BOM.csv` | Lista de materiales exportada de KiCad |
| `BOM/BOM_LCSC.csv` | BOM con códigos LCSC, precio y existencias, más el motor y los sensores de CRCibernética (se sube en lcsc.com/bom) |
| `BOM/bom_lcsc.py` | Regenera `BOM_LCSC.csv` desde el esquemático y el catálogo local de JLCPCB/LCSC (`python3 BOM/bom_lcsc.py`) |
| `docs/esquematico.pdf` | Esquemático en PDF |
| `docs/render_3d_*.png` | Renders 3D de ambas caras |

## Conectores

| Ref. | Función | Pines |
| --- | --- | --- |
| J1 | Barrel jack 5,5/2,1 mm para la batería de 9 V | Centro: +9V, exterior: GND |
| SW1 | Interruptor de encendido | ON / OFF |
| J3 | Motor DC (borde derecho) | M+ (OUT1), M− (OUT4) del L293D |
| J4 / J5 | Fotoresistencias superior/inferior | S (LDR), G (GND) |
| J6 / J7 | Sensores KY-032 superior/inferior | + (5 V), G (GND), S (salida) |

## Cambios respecto a la simulación

1. **Habilitación del L293D.** En Proteus, las AND controlaban EN1/EN2 y el
   modelo simulado pone la salida en bajo cuando EN = 0. Un L293D real deja la
   salida en alta impedancia, de modo que el motor (conectado entre OUT1 y OUT4)
   no recibiría corriente. En la PCB, EN1/EN2 quedan fijos a +5 V y las AND
   manejan directamente IN1/IN4. La lógica resultante es la misma que la
   simulada: `OUT1 = /AMP_UP · KY_DN` y `OUT4 = /AMP_DN · KY_UP`.
2. **Histéresis en los comparadores.** El paper describe oscilaciones cuando la
   luz es similar en ambas fotoresistencias. R3/R5 (22 kΩ) y R4/R6 (470 kΩ)
   añaden realimentación positiva (unos cientos de mV de histéresis). Para
   volver al comportamiento original, no monte R4/R6 y sustituya R3/R5 por
   puentes de 0 Ω.
3. **Resistencias de bajada en KY-032 (R8/R9, 100 kΩ).** Si un sensor se
   desconecta, su entrada queda en 0 y el movimiento hacia ese extremo se
   bloquea.
4. **Componentes reales.** Los 741 de la simulación pasan a un LM358 doble,
   como en la maqueta. Las compuertas son 74HCT04/74HCT08, que aceptan como
   nivel alto la salida del LM358 (~3.5 V con 5 V de alimentación). También
   sirven 74LS04/74LS08.
5. **Desacoplo e indicador.** Hay un condensador de 100 nF por circuito
   integrado, los electrolíticos C6/C7 de la fuente y un LED que indica que la
   placa está encendida.
6. **Alimentación por batería de 9 V.** Ver la sección *Alimentación*.

## Fabricación (JLCPCB)

Suba `fabricacion/solar_follower_gerbers.zip` con estos parámetros: 2 capas, FR-4,
1,6 mm, cobre de 1 oz. El diseño se verificó contra las
[capacidades de JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) con el
archivo de reglas `solar_follower.kicad_dru`, que forma parte del proyecto, así que
cualquier DRC en KiCad lo vuelve a comprobar:

| Parámetro | Diseño | Mínimo JLCPCB |
| --- | --- | --- |
| Ancho de pista | 0,35 mm (señal) / 0,8–1,0 mm (potencia) | 0,10 mm |
| Separación cobre-cobre | 0,25–0,30 mm (planos 0,4 mm) | 0,10 mm |
| Cobre al borde | 0,5 mm | 0,2 mm |
| Vía (taladro / diámetro) | 0,4 / 0,8 mm | 0,15 / 0,25 mm |
| Taladro PTH mínimo | 0,8 mm | 0,15 mm (recomendado ≥ 0,5 mm) |
| Anillo anular PTH mínimo | 0,25 mm (ranuras del jack) | 0,18 mm (recomendado 0,25 mm) |
| Ranuras metalizadas (jack) | 1,0 × 3,0 mm | ancho ≥ 0,5 mm, largo ≥ 2 × ancho |
| Agujeros sin metalizar | 3,2 mm | 0,5 mm |
| Agujero a agujero / PTH a pista | ≥ 0,45 / ≥ 0,28 mm | 0,45 / 0,28 mm |
| Serigrafía: alto de texto / trazo / línea | ≥ 1,0 / ≥ 0,167 / 0,15 mm | 1,0 / 0,15 / 0,15 mm |

El DRC informa 2 avisos `lib_footprint_mismatch` en J1 y J3: es intencional, porque
se quitó de esas huellas el trazo de serigrafía que caía sobre el borde de la placa.

U5 disipa unos 0,5 W ((9 V − 5 V) × ~0,1 A), así que no necesita disipador.
Puede usarse cualquier adaptador de 7–24 V con plug de 5,5/2,1 mm en J1 en lugar de
la batería: C6 está dimensionado para 25 V. Compruebe que el motor tolere esa tensión.
