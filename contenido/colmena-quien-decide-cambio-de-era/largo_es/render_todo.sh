#!/bin/bash
# Render de la versión con narrador en español (correr desde largo_es/)
export COLMENA_ES=1
(cd ../piloto_en && python3 render_piloto.py) &
for c in c1 c2 c3 c4 c5 c6 c7; do python3 ../largo_en/render_largo.py $c & done
wait
