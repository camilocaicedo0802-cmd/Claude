#!/bin/bash
# Regraba SOLO el cierre de la presentadora (K2 y K5) con el mismo modelo, voz y perfil de su toma (gemini-3.1-flash-tts-preview, Pulcherrima).
set -e
S=/tmp/claude-0/-home-user-Claude/89fb9332-1428-5876-823c-b89791e99771/scratchpad
R=/home/user/Claude/geoda/videos/GEO-TOFU-A4-02/vo; G=$(cat ~/.geoda_work)
cd $R
printf 'Se llama Geóda: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.\nSe llama Geóda, y no pagas nada ahora: la pagas cuando te llegue a la casa.\n' > frases_cierre.txt
python3 $S/tts_31f.py cierre${1}.wav Pulcherrima perfil_pres.txt frases_cierre.txt
rm -f cierre${1}.wav.pcm cierre${1}.wav.req.json
python3 -c "import sys; sys.path.insert(0,'$G/tools'); from pauses import segments; print([(round(a,2),round(b,2)) for a,b in segments('cierre${1}.wav',0.08,0.05)])"
