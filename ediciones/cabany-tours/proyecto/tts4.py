import sys, os, json, base64, urllib.request
k, voice, out = sys.argv[1:4]
text=open(f'{k}.txt').read().strip().replace('cabany panamá','kabáni panamá').replace('Cabany','Kabáni')
st={'G':'Say this in Latin American Spanish as an excited, smiling young travel creator, fast and punchy, shouting the numbers:',
'V':'Say this in Latin American Spanish as a deep-voiced movie trailer narrator, intriguing at first, thrilling when the sun rises, warm and smiling at the breakfast part:',
'R':'Say this in Latin American Spanish as a thrilled young man full of adrenaline, very fast, fun, almost shouting:',
'A':'Say this in Latin American Spanish as a soft, warm, serene female spa guide speaking close to the microphone, relaxed but not slow:'}[k]
body={"contents":[{"parts":[{"text":st+"\n\n"+text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
try: r=json.load(urllib.request.urlopen(req,timeout=300))
except urllib.error.HTTPError as e: print(k,'HTTP',e.code,e.read().decode()[:300]); sys.exit(1)
d=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
if d[:4]!=b'RIFF':
    import wave; w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(d); w.close()
else: open(out,'wb').write(d)
print('ok',out,len(d)/48000)
