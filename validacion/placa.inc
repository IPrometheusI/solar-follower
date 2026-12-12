* Conexiones cotejadas con la netlist XML de solar_follower.kicad_sch.
* J1.1=bat_in. J3.1=mot_a, J3.2=mot_b. J4/5 y J6/7 son externos.
Rsw1 bat_in bat_sw {rsw}
D2 bat_sw vbat Schottky5819
C5 vbat 0 100n
Resr6 vbat c6i {esr6}
C6 c6i 0 100u
XU5 vbat v5 LM2940_APROX drop={drop} vref={vref}
Resr7 v5 c7i {esr7}
C7 c7i 0 47u
C1 v5 0 100n
C2 v5 0 100n
C3 v5 0 100n
C4 v5 0 100n
R7 v5 led_a 1k
D1 led_a 0 LedRojo

R1 v5 ldr_up {r1v}
R2 v5 ldr_dn {r2v}
R3 ldr_up cmp_up_p 22k
R4 cmp_up_p amp_up 470k
R5 ldr_dn cmp_dn_p 22k
R6 cmp_dn_p amp_dn 470k
XU1A cmp_up_p ldr_dn amp_up v5 LM358_CMP vos={vos_up}
XU1B cmp_dn_p ldr_up amp_dn v5 LM358_CMP vos={vos_dn}
XU2A amp_up not_up v5 HCT04
XU2B amp_dn not_dn v5 HCT04
R8 ky_up 0 100k
R9 ky_dn 0 100k
XU3B not_up ky_dn drv_a v5 HCT08
XU3A not_dn ky_up drv_b v5 HCT08
XU4_1 drv_a v5 mot_a vbat L293D_MEDIO
XU4_4 drv_b v5 mot_b vbat L293D_MEDIO

* Reposo equivalente de U1-U4. Los estados de U4 incluyen sus canales sin carga.
Bic5 v5 0 I={(.046-.007*(estado(v(drv_a),1.8)+estado(v(drv_b),1.8)))*estado(v(v5),2)}
Bicbat vbat 0 I={(.002+.0035*(estado(v(drv_a),1.8)+estado(v(drv_b),1.8)))*estado(v(v5),2)}
