# Implementación mecánica 3D del seguidor solar

El ensamble y los renders de Fusion integran la PCB con L293D del commit `b4e8275`.
La [revisión 4.1](../PCB/README.md) conserva el contorno, los agujeros H2/H3/H4 y la
posición de J1, J3, J4–J7 y D1. `assets/solar_follower_pcb.step` corresponde a la
revisión 4.0, sin la resistencia vertical R12 que añade la 4.1; el archivo `.f3d` y los
STEP del ensamble todavía llevan la placa de `b4e8275`.
La altura de U3 (L7805 en TO-220 vertical, ≈ 16 mm) queda por comprobar bajo la tapa.

Diseño CAD paramétrico en Autodesk Fusion de la versión 2 del seguidor solar de
un eje, pensado para impresión 3D (FDM) con fijaciones métricas M3 reales e
integración directa de la PCB en KiCad (con serigrafía, pistas, zonas de cobre
y pads dorados), el motorreductor `DG01D` y los dos finales de carrera ópticos
`KY-032`.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="renders/iso_inclinado.png" alt="Vista isométrica con panel inclinado" width="420"><br>
      <sub>Chasis compacto en T con eje móvil inclinado a +30°</sub>
    </td>
    <td align="center" width="50%">
      <img src="renders/interior_abierto.png" alt="Distribución interna sin tapa superior" width="420"><br>
      <sub>Interior sin espacio desperdiciado: PCB centrada, torre DG01D y KY-032</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="renders/pcb_serigrafia_detalle.png" alt="Detalle de la PCB con serigrafía en Fusion" width="420"><br>
      <sub>PCB con serigrafía completa (logo TEC, autores, pistas y pads)</sub>
    </td>
    <td align="center" width="50%">
      <img src="renders/lateral_izquierdo_jack.png" alt="Vista lateral izquierda con puerto J1" width="420"><br>
      <sub>Puerto lateral del barrel jack J1 (alimentación externa) y accesos KY-032</sub>
    </td>
  </tr>
</table>

## Mejoras respecto a la maqueta de la versión 1

- **Chasis simétrico en T sin espacio de batería interna:** al exponerse el
  conector barrel jack `J1` hacia el exterior en el costado izquierdo de la
  consola frontal (`88 mm` de ancho), se eliminó el compartimento interno de
  batería y se centró la PCB (`76,5 × 48 mm`) frente al usuario. El ala trasera
  (`156 × 44 mm`) aloja únicamente la torre del motor y los dos sensores
  `KY-032` bajo los extremos del panel, reduciendo el volumen impreso en ~25 %.
- **PCB 3D con serigrafía y cobre reales:** `assets/solar_follower_pcb.step` se
  exportó desde KiCad con `--include-tracks --include-pads --include-zones
  --include-silkscreen` (sin `--include-soldermask`, ya que en Fusion se vuelve
  opaca y oculta el cobre) y se colorearon sus capas en Fusion (`RGB(29,67,48)`
  sustrato, `RGB(76,80,54)` cobre, `RGB(214,178,84)` pads y blanco mate para la
  serigrafía superior e inferior).
- **Accionamiento simétrico de doble eje (`DG01D`):** aprovecha ambos extremos
  del eje doble-D (`36,7 mm`) mediante una horquilla en U con acoples doble-D y
  retención axial M3, eliminando el brazo en voladizo de un solo lado.
- **Eje móvil articulado en CAD (`±40°`):** subensamble `Eje_Movil_Panel` con
  unión de revolución (`Eje_Panel_Revolute`) limitada a `[-40°, +40°]`.
- **Sensores `KY-032` integrados y calibrables:** montados verticalmente sobre
  postes internos con alivio trasero de 2,2 mm para pines de soldadura, ventana
  superior al ras para el emisor/receptor IR y dos orificios laterales por
  costado para calibrar los potenciómetros con destornillador sin abrir la caja.
- **Panel solar simulado con deflectores ópticos:** bandeja de `140 × 72 mm` con
  12 celdas fotovoltaicas en relieve (6×2 apto para cambio de filamento),
  alojamientos para las dos LDR `GL5528`, canal inferior para cables y aletas
  deflectoras de luz para mejorar el seguimiento diferencial.

## Contenido de la carpeta

| Ruta | Descripción |
| --- | --- |
| `Solar_Follower_v2.f3d` | Archivo nativo paramétrico de Autodesk Fusion (timeline completo, parámetros de usuario y unión de revolución) |
| `step/Solar_Follower_v2_Ensamble.step` | Ensamble completo en formato STEP (carcasa, PCB con serigrafía, sensores, motor y fijaciones) |
| `stl/01_Base_Carcasa.stl` | Carcasa inferior en T con puerto `J1`, postes `KY-032` y alojamientos para insertos M3 |
| `stl/02_Tapa_Superior.stl` | Tapa superior desmontable con ventana centrada de exhibición de la PCB, torre y sensores `KY-032` |
| `stl/03_Torre_Motor_DG01D.stl` | Torre modular vertical con mordazas, cajas hexagonales para tuercas M3 y cuna del motor DC130 |
| `stl/04_Horquilla_Eje.stl` | Horquilla simétrica de doble brazo con acoples doble-D (`5,65 × 3,85 mm`) |
| `stl/05_Marco_Panel_Solar.stl` | Marco del panel solar simulado con alojamientos LDR, canal de cables y deflectores ópticos |
| `stl/06_Celdas_Solares_Sim.stl` | Placa de 12 celdas fotovoltaicas simuladas (6×2) en relieve sobre sustrato tipo busbar |
| `step/01_*.step` – `step/06_*.step` | Piezas imprimibles individuales en STEP |
| `assets/solar_follower_pcb.step` | Modelo 3D STEP de la PCB con pistas, zonas, pads y serigrafía exportado desde `PCB/solar_follower.kicad_pcb` |
| `renders/*.png` | Vistas de verificación generadas desde Autodesk Fusion |

## Fijaciones utilizadas (`/Users/lockheed/Desktop/Astra3D/Fijaciones`)

Todas las fijaciones del ensamble provienen de la biblioteca local de Astra3D
(47 piezas en total):

| Cantidad | Componente (Astra3D) | Ubicación |
| --- | --- | --- |
| 16 | `Inserto ruthex RX-M3x5.7` | 6 perímetro tapa, 4 piso torre motor, 2 postes `KY-032`, 4 puente horquilla |
| 3 | `Separador nylon M3x10 hembra-hembra` | Soporte aislante de la PCB en `H2`, `H3` y `H4` |
| 12 | `M3x8 Botón ISO 7380` | 6 tapa superior, 4 marco del panel a horquilla, 2 fijación axial en eje `DG01D` |
| 8 | `M3x6 Botón ISO 7380` | 3 PCB superior, 3 base inferior a separadores (avellanados al ras), 2 sensores `KY-032` |
| 4 | `M3x8 Allen ISO 4762` | Brida inferior de la torre del motor hacia el piso de la carcasa |
| 2 | `M3x25 Allen ISO 4762` | Sujeción pasante de la caja de engranes del `DG01D` en la torre |
| 2 | `M3 Tuerca ISO 4032 (negra)` | Cajas hexagonales traseras de la torre del motor |

## Componentes electrónicos y activos integrados

- **PCB de control:** `assets/solar_follower_pcb.step` (generada desde
  [`../PCB/solar_follower.kicad_pcb`](../PCB/solar_follower.kicad_pcb),
  `76,5 × 48,0 mm`, agujeros M3 `H2/H3/H4`, con pistas, pads, zonas y
  serigrafía de ambas caras).
- **Sensores de fin de carrera (×2):** `KY-032-1.stp` de `Astra3D/Assets/`.
- **Motorreductor `DG01D`:** modelado paramétricamente con cotas exactas de hoja
  de datos (`37 × 22,5 × 18,8 mm`, eje doble-D `Ø5,4 × 3,6 mm` de `36,7 mm`,
  orificios M3 a paso `17,5 mm` y motor DC130 de `27,2 mm`), ya que la API local
  `ImportManager` de Fusion no importa archivos CATIA `.CATProduct`/`.CATPart`
  sin traducción en la nube.

## Recomendaciones de impresión 3D (FDM)

- **Material:** PLA+ o PETG (recomendado PETG si el equipo se prueba al sol).
- **Boquilla / altura de capa:** `0,4 mm` / `0,20 mm` (`0,16 mm` en
  `04_Horquilla_Eje` para máxima precisión en los acoples doble-D).
- **Perímetros y relleno:** 3–4 perímetros (`≥ 1,2 mm`), relleno gyroid `20 %`
  (`35 %` en `03_Torre_Motor_DG01D` y `04_Horquilla_Eje`).
- **Soportes:**
  - `01_Base_Carcasa`, `02_Tapa_Superior`, `05_Marco_Panel_Solar` y
    `06_Celdas_Solares_Sim`: **sin soportes**.
  - `03_Torre_Motor_DG01D`: vertical sobre su brida base (soportes solo tocando
    la cama bajo los puentes de las mordazas si se requiere).
  - `04_Horquilla_Eje`: invertida (puente plano sobre la cama, brazos hacia
    arriba) — **sin soportes**.
- **Color dual en `06_Celdas_Solares_Sim`:** filamento plata/blanco hasta
  `Z = 1,4 mm` y cambio a azul oscuro/negro en las últimas 3 capas (`0,6 mm`).

## Orden de ensamblaje sugerido

1. Instalar los **16 insertos térmicos Ruthex M3×5,7** (6 perímetro de base,
   4 piso de torre, 2 postes `KY-032`, 4 puente de la horquilla).
2. Fijar los **3 separadores de nylon M3×10** desde la cara inferior de la base
   con 3 tornillos `M3×6 Botón` (quedan avellanados al ras).
3. Montar la **PCB** sobre los separadores con 3 tornillos `M3×6 Botón`,
   alineando el barrel jack `J1` con el recorte lateral izquierdo.
4. Atornillar los dos módulos **`KY-032`** a sus postes verticales con 2
   tornillos `M3×6 Botón` (LEDs IR hacia arriba y potenciómetros hacia afuera).
   Calíbrelos para que disparen a 22° de inclinación del panel.
5. Insertar el motor **`DG01D`** en `03_Torre_Motor_DG01D`, colocar las 2
   tuercas M3 en sus cajas hexagonales traseras y apretar con 2 tornillos
   `M3×25 Allen`.
6. Fijar la torre del motor al piso de la base con 4 tornillos `M3×8 Allen` y
   conectar cables del motor (`J3`), sensores (`J6`/`J7`) y LDR (`J4`/`J5`).
7. Cerrar `02_Tapa_Superior` con 6 tornillos `M3×8 Botón`.
8. Montar `04_Horquilla_Eje` sobre ambos extremos del eje doble-D del `DG01D` y
   asegurar axialmente con 2 tornillos `M3×8 Botón`.
9. Atornillar `05_Marco_Panel_Solar` a la horquilla con 4 tornillos `M3×8 Botón`,
   instalar las dos LDR `GL5528` con sus cables por el canal inferior y encajar
   `06_Celdas_Solares_Sim`.
