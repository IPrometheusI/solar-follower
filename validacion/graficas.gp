# Ejecutar desde validacion/ con gnuplot graficas.gp
set encoding utf8
set terminal pngcairo size 1200,800 enhanced font "Helvetica,16"
set datafile columnheaders
set grid ytics lc rgb "#d6dde5"
set border 3 lc rgb "#58697b"
set tics nomirror
set key top right opaque
set style line 1 lc rgb "#005c99" lw 2.5
set style line 2 lc rgb "#c04322" lw 2.5
set style line 3 lc rgb "#23806c" lw 2.5
set style line 4 lc rgb "#606d7b" lw 1.6 dt 2

set output "resultados/seguimiento.png"
set multiplot layout 3,1 title "Respuesta del seguidor solar"
set lmargin 10
set rmargin 4
set xrange [0:1.85]
set format x ""
set object 1 rect from first .380, graph 0 to first .540, graph 1 behind fc rgb "#f0e4a2" fs solid .55 noborder
set object 2 rect from first .940, graph 0 to first 1.080, graph 1 behind fc rgb "#f0e4a2" fs solid .55 noborder
set ylabel "KY (V)"
set yrange [-.5:7.2]
set ytics 0, 2.5, 5
set label 1 "LDR iguales" at .460, 5.65 center font ",13"
set label 2 "LDR iguales" at 1.01, 5.65 center font ",13"
plot "resultados/seguimiento.dat" using 1:9 with lines ls 1 title "KY-UP", \
     "" using 1:10 with lines ls 2 dt 2 title "KY-DN"
unset label 1
unset label 2
set ylabel "DRV (V)"
plot "resultados/seguimiento.dat" using 1:11 with lines ls 1 title "DRV_A", \
     "" using 1:12 with lines ls 2 title "DRV_B"
set ylabel "Motor (V)"
set xlabel "Tiempo (s)"
set format x "%.1f"
set yrange [-8:8]
set ytics -6,3,6
plot 0 with lines ls 4 notitle, "resultados/seguimiento.dat" using 1:13 with lines ls 3 title "J3.1 − J3.2"
unset multiplot
unset object 1
unset object 2

set output "resultados/histeresis.png"
set multiplot layout 2,1 title "Histéresis al variar la resistencia de la LDR superior"
set lmargin 13
set xrange [20:85]
set format x ""
set ylabel "J3.1 − J3.2 (V)"
set xlabel ""
set yrange [-10:10]
set ytics -10,5,10
set arrow 1 from first 47, graph 0 to first 47, graph 1 nohead ls 4
set label 1 "LDR iguales" at 47,8.8 center font ",13"
plot "resultados/histeresis.dat" using ($1<0.45?$2:1/0):10 with lines ls 1 title "Resistencia en aumento", \
     "" using ($1>=0.45?$2:1/0):10 with lines ls 2 dt 2 title "Resistencia en descenso"
unset label 1
set ylabel "LDR UP − LDR DN (V)"
set xlabel "Resistencia de la LDR superior (kΩ)"
set format x "%.0f"
set yrange [-1.2:1.2]
set ytics -.9,.3,.9
plot 0 with lines ls 4 notitle, \
     "resultados/histeresis.dat" using ($1<0.45?$2:1/0):5 with lines ls 1 notitle, \
     "" using ($1>=0.45?$2:1/0):5 with lines ls 2 dt 2 notitle
unset multiplot
unset arrow 1

set output "resultados/alimentacion.png"
set multiplot layout 2,1 title "Corriente de arranque y caída de alimentación"
set lmargin 10
set xrange [8:50]
set format x ""
set xlabel ""
set ylabel "Motor (A)"
set yrange [0:1.26]
set ytics 0,.3,1.2
plot .6 with lines ls 4 title "Límite continuo L293D", \
     "resultados/alimentacion_9V_1ohm_movil.dat" using ($1*1000):7 with lines ls 1 title "9 V | rotor móvil", \
     "resultados/alimentacion_9V_1ohm_bloqueado.dat" using ($1*1000):7 with lines ls 2 title "9 V | rotor bloqueado"
set ylabel "Lógica (V)"
set xlabel "Tiempo (ms)"
set format x "%.0f"
set yrange [3.4:5.3]
set ytics 3.5,.5,5.0
plot 4.5 with lines ls 4 title "Mínimo de 74HCT04/08", \
     "resultados/alimentacion_9V_1ohm_movil.dat" using ($1*1000):4 with lines ls 1 title "9 V, 1 Ω", \
     "resultados/alimentacion_6p5V_6ohm_movil.dat" using ($1*1000):4 with lines ls 3 title "6,5 V, 6 Ω"
unset multiplot
set output
