* Netlist de la revisión 4.1. revalidar.py lo coteja con PCB/solar_follower.kicad_sch.
D2 bat_in vbat Rect4007
Resr4 vbat c4i .3
C4 c4i 0 100u
C3 vbat 0 100n
XU3 vbat v5 L7805_APROX
Resr5 v5 c5i 1
C5 c5i 0 10u
C1 v5 0 100n
C2 v5 0 100n
R7 v5 led_a 1k
D1 led_a 0 LedRojo
* Consumo lógico del L293D (VSS) con sus salidas activas.
Bvss v5 0 I={.024*estado(v(v5),2)}

R1 v5 ldr_up {r1v}
R2 v5 ldr_dn {r2v}
R10 ldr_up 0 {r10v}
R11 ldr_dn 0 {r11v}
R3 ldr_up cmp_up_p {r3v}
R4 cmp_up_p v5 {r4v}
R5 ldr_dn cmp_dn_p {r5v}
R6 cmp_dn_p v5 {r6v}
XU1A cmp_up_p ldr_dn drv_b v5 LM393_OC vos={vos_up}
XU1B cmp_dn_p ldr_up drv_a v5 LM393_OC vos={vos_dn}
R8 v5 drv_b {r8v}
R9 v5 drv_a {r9v}
D3 drv_a ky_dn Senal4148
D4 drv_b ky_up Senal4148
* Fuga mínima para que un KY desconectado tenga punto de operación DC.
Rfuga_up ky_up 0 100meg
Rfuga_dn ky_dn 0 100meg
XU2A drv_a v5 mot_a vbat L293D_MEDIO
XU2B drv_b v5 mot_b vbat L293D_MEDIO
* R12 en serie con el motor: J3.1 = mot_m, J3.2 = mot_b.
R12 mot_a mot_m {r12v}
