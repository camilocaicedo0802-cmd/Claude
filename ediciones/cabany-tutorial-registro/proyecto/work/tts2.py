import sys, os, json, base64, urllib.request, re
model, voice, out, src, mode = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
text = open(src).read().strip()
for a, b in [('cabany panamá punto com', 'kabáni panamá punto com'), ('Cabany', 'Kabáni'), ('RUC', 'ruc'), ('ATP', 'a te pe'), ('Yappy', 'Yapi')]:
    text = text.replace(a, b)
notes = {
 'reel': "Style: locutor hombre joven, enérgico y cercano, con sonrisa en la voz, como un creador de contenido que muestra un truco útil en un reel.\nPacing: ágil y dinámico, frases cortas, pausas mínimas.",
 'tut': "Style: locutor hombre, cálido, claro y confiable, como un guía amigable que explica un tutorial en YouTube.\nPacing: ágil pero claro, pausas breves entre pasos; nunca lento.",
}[mode]
prompt = ("# AUDIO PROFILE: Mateo\n## Locutor de Kabáni Panamá\n\n"
          "### DIRECTOR'S NOTES\n" + notes + "\nAccent: español latinoamericano neutro (Panamá).\n\n"
          "#### TRANSCRIPT\n" + text)
body = {"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
try:
    r = json.load(urllib.request.urlopen(req, timeout=400))
except urllib.error.HTTPError as e:
    print('HTTP', e.code, e.read().decode()[:800]); sys.exit(1)
part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
data = base64.b64decode(part["data"]); mt = part.get("mimeType", "")
if data[:4] == b'RIFF':
    open(out, 'wb').write(data)
else:
    import wave
    rate = int(mt.split("rate=")[1].split(";")[0]) if "rate=" in mt else 24000
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
print("ok", out, mt, len(data))
