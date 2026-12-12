# Modelos 3D de la PCB rev. 3.2

Los modelos STEP proceden de la JLCEDA/EasyEDA Official Library y están
enlazados desde la placa de KiCad con rutas relativas al proyecto.
[EasyEDA](https://easyeda.com/) · [JLCEDA](https://lceda.cn/)

| Ref. | Componente | Modelo | Catálogo |
| --- | --- | --- | --- |
| U4 | Texas Instruments DRV8833PWPR | [STEP](C50506_DRV8833PWPR.step) | [LCSC C50506](https://www.lcsc.com/product-detail/C50506.html) |
| U5 | YLPTEC K7805-2000R3, pines rectos | [STEP](C18212380_K7805-2000R3.step) | [LCSC C18212380](https://www.lcsc.com/product-detail/C18212380.html) |

En el visor 3D de KiCad, la marca de pin 1 de U4 coincide con la orientación
de su huella. El modelo de U5 lleva un giro y un desplazamiento para centrar
sus tres pines sobre los taladros de la placa.

El K7805 usa la [huella local](../huellas.pretty/K7805-2000R3.kicad_mod).
Su cuerpo mide 11,5 × 9 × 17,5 mm. U5 se desplazó 2 mm hacia el borde
para dar espacio a U3, C3 y FB1.
[Plano de YLPTEC](https://datasheet.lcsc.com/datasheet/pdf/06ea2024fc53108821a9233280dee56e.pdf?productCode=C18212380)

El [STEP del TSR 2-2450](C5198099_TSR-2-2450.step) corresponde a la configuración
previa documentada en la validación original.
[LCSC C5198099](https://www.lcsc.com/product-detail/C5198099.html)
