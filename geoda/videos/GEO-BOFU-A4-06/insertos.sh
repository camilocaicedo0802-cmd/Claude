#!/bin/bash
# GEO-BOFU-A4-06 · insertos (antes de build.py). G = carpeta de trabajo (~/.geoda_work).
set -e; G=$(cat ~/.geoda_work); mkdir -p $G/a406/tmp; cd $G/a406/tmp
# cierre K4: estante casi vacío (Kling, cámara quieta) + 2 GEODA reales (tubo) en la repisa de abajo
EC_TINT=1.0,0.95,0.88 python3 $G/tools/endcard_anim.py $G/hf/k46_shelf_0.mp4 cta_k4_real.mp4 6.5 360 1238 400,590 tubo
# Hook B: botón '2 = 3' en 3D (cp m3d_a406.js $G/m3d/a406.js; jobs/a406_hb.json = {"mod":"a406","scene":"hb","dur":3.2})
cd $G/m3d && bash runjobs.sh out406 jobs_406.txt
# reutilizados: m3d/out404/m3_a404_b5.mp4 (pedestal '1 AÑO', A4-04) y m3d/out79/m3_a307_b4.mp4 (sello 14 días, A3-07)
