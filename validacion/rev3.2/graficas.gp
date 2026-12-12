set encoding utf8
set terminal pngcairo size 1150,720 enhanced font "Helvetica,15"
set datafile columnheaders
set grid ytics lc rgb "#d4dde3"
set tics nomirror
set border 3 lc rgb "#5b6875"
set key top right opaque
set style line 1 lc rgb "#005b93" lw 2.5
set style line 2 lc rgb "#b74327" lw 2.5
set style line 3 lc rgb "#006a59" lw 2
set style line 4 lc rgb "#637484" lw 1.5 dt 2

set output "resultados/revalidacion.png"
set multiplot layout 2,1 title "Revalidación del seguidor solar · revisión 3.2"
set lmargin 10
set rmargin 5
set xrange [0:1.85]
set yrange [-6.2:7.7]
set ylabel "Tensión en J3 (V)"
set xlabel "Tiempo (s)"
set ytics -6,3,6
set object 1 rect from first .38, graph 0 to first .54, graph 1 behind fc rgb "#f0e4a2" fs solid .6 noborder
set object 2 rect from first .94, graph 0 to first 1.08, graph 1 behind fc rgb "#f0e4a2" fs solid .6 noborder
set label 1 "LDR iguales" at .46,6.4 center font ",12"
set label 2 "LDR iguales" at 1.01,6.4 center font ",12"
plot 0 with lines ls 4 notitle, \
     "resultados/seguimiento_nominal.dat" using 1:13 with lines ls 1 title "Sentido y parada del motor"
unset label 1
unset label 2
unset object 1
unset object 2
set xrange [8:100]
set yrange [0:1.18]
set xlabel "Tiempo desde el inicio de la prueba (ms)"
set ylabel "Corriente (A)"
set ytics 0,.25,1
plot .2/.22 with lines ls 4 title "Límite nominal", \
     "resultados/9V_1ohm_arranque.dat" using ($1*1000):7 with lines ls 3 title "Motor en marcha", \
     "resultados/9V_1ohm_bloqueo.dat" using ($1*1000):7 with lines ls 2 title "Rotor bloqueado"
unset multiplot
set output
