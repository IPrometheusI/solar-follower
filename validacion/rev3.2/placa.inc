* Redes de señal cotejadas con el esquemático KiCad, rev. 3.2.
* SW1 cierra la puerta a masa en ON. R13 apaga Q1 en OFF.
D2 bat_in bat_prot Schottky5819
R13 bat_prot sw_gate 100k
Ssw1 sw_gate 0 encendido 0 Interruptor
Bqcmd qcmd 0 V={v(bat_prot,sw_gate)}
Sq1 bat_prot vbat qcmd 0 LlavePMOS
Dq1 vbat bat_prot CuerpoPMOS
C5 vbat 0 100n
Resr6 vbat c6i .15
C6 c6i 0 100u
XU5 vbat v5_mot TSR2_2450
Rfb1 v5_mot fb1i .1
Lfb1 fb1i v5 1u
Resr7 v5 c7i .30
C7 c7i 0 47u
C1 v5 0 100n
C2 v5 0 100n
C3 v5 0 100n
C4 v5_mot 0 100n
* C8 de 22 uF nominal. Se modelan 10 uF efectivos bajo polarización.
C8 v5_mot 0 10u
C9 vint 0 2.2u
C10 vcp v5_mot 10n
Resr11 v5_mot c11i .12
C11 c11i 0 220u
C12 v5 0 100n
R7 v5 led_a 1k
D1 led_a 0 LedRojo
XU6 v5 motor_ready MCP100_475
Bconsumo v5 0 I={.004*estado(v(v5),2)}

R1 v5 ldr_up {r1v}
R2 v5 ldr_dn {r2v}
R3 ldr_up cmp_up_p {r3v}
R4 cmp_up_p v5 {r4v}
R5 ldr_dn cmp_dn_p {r5v}
R6 cmp_dn_p v5 {r6v}
R10 ldr_up 0 {r10v}
R11 ldr_dn 0 {r11v}
XU1A cmp_up_p ldr_dn amp_up v5 LM358_CMP vos={vos_up}
XU1B cmp_dn_p ldr_up amp_dn v5 LM358_CMP vos={vos_dn}
XU2A amp_up not_up v5 HCT04
XU2B amp_dn not_dn v5 HCT04
R8 ky_up 0 100k
R9 ky_dn 0 100k
XU3B not_up ky_dn drv_a v5 HCT08
XU3A not_dn ky_up drv_b v5 HCT08
XU2C drv_b in_a v5 HCT04
XU2D drv_a in_b v5 HCT04
R12 aisen 0 {shunt}
XU4 in_a in_b motor_ready v5_mot mot_a mot_b aisen vint vcp DRV8833_AVG trip={trip}
