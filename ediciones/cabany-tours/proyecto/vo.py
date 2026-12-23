"""Cut the chosen voice takes into phrases and lay them on the music grid. Output vo_X.wav (48k) + vo_X.json (words in reel time)."""
import sys,subprocess,json,os,numpy as np
V='/tmp/claude-0/s/667985065710/scratchpad/t/voice'; SR=48000
def load(f,ss,to,sp):
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-to',f'{to:.3f}','-i',f'{V}/{f}.wav','-af',f'aresample={SR},rubberband=tempo={sp}:pitchq=quality:transients=smooth' if sp!=1 else f'aresample={SR}','-ac','1','-f','f32le','-'],capture_output=True)
    if b.returncode: raise SystemExit(b.stderr.decode())
    return np.frombuffer(b.stdout,np.float32).copy()
# reel: (take, speed, dur, [(raw start hint, raw end hint, reel time of first sound)])
P=.495868
R={
'G':('G_3',1.07,46.4,[(7.50,12.52,.12),(12.52,15.36,5.95),(15.36,20.80,None),(20.80,22.92,None),(22.92,28.70,15.87),(28.70,36.28,21.82),(36.28,45.22,29.85),(45.22,48.52,39.72)]),
'V':('V_1',1.06,38.6,[(27.95,32.02,1.35),(32.02,36.56,None),(36.56,41.40,None),(41.40,'de repente',None),('sale',47.10,18.12),(47.10,52.85,20.6),(52.85,58.12,26.15),(58.12,61.70,31.2),(61.70,63.42,34.5)]),
'R':('R_3',1.02,25.6,[(6.05,9.45,.45),(9.45,13.78,4.5),(13.78,16.24,9.0),(16.24,18.44,11.6),(18.44,20.38,16.2),(20.38,24.38,18.35)]),
'A':('A_1',1.04,34.6,[(26.70,30.80,.75),(30.80,36.98,5.15),(36.98,41.86,None),(41.86,46.98,None),(46.98,53.10,None),(53.10,58.24,None)]),
}
if __name__=='__main__':
  for k in sys.argv[1:]:
    take,sp,dur,ph=R[k]; W=json.load(open(f'{V}/{take}.w.json')); raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{V}/{take}.wav','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    e=np.sqrt(np.convolve(raw**2,np.ones(320)/320,'same'))
    def quiet(t,w=.16):   # snap a cut to the quietest instant nearby
        a=int((t-w)*16000); b=int((t+w)*16000); return (a+np.argmin(e[a:b]))/16000
    def find(x,after): 
        ws=x.split(); 
        for i in range(len(W)):
            if W[i][1]>=after and [w[0].lower().strip('.,¡!¿?…') for w in W[i:i+len(ws)]]==ws: return W[i],W[i+len(ws)-1]
        raise SystemExit('no '+x)
    out=np.zeros(int(dur*SR),np.float32); words=[]; cur=0; last=0
    for a,b,t in ph:
        a=45.47 if a=='sale' else quiet(find(a,30)[0][1]-.06,.08) if isinstance(a,str) else quiet(a); b=45.47 if b=='de repente' else quiet(find(b,30)[1][2]+.08,.10) if isinstance(b,str) else (quiet(b) if b<len(raw)/16000-.2 else len(raw)/16000)
        x=load(take,a,b,sp); 
        th=.012; nz=np.where(np.abs(x)>th)[0]; lead=nz[0]/SR if len(nz) else 0
        if t is None: st=cur            # contiguous with previous phrase
        else: st=max(0,t-lead)
        f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
        i=int(st*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]; 
        for w in W:
            m=(w[1]+w[2])/2
            if a<=m<b: words.append([w[0],round(st+(max(w[1],a)-a)/sp,3),round(st+(w[2]-a)/sp,3)])
        if st<last-.02: print('  OVERLAP',k,a,st,last)
        last=st+nz[-1]/SR; cur=st+len(x)/SR; print(f'  {k} {a:.2f}-{b:.2f} -> {st:.2f}..{last:.2f}')
    out.astype('<f4').tofile(f'{V}/vo_{k}.f32'); json.dump(words,open(f'{V}/vo_{k}.json','w'),ensure_ascii=False)
    print(k,' '.join(f'{i}:{w[0]}@{w[1]:.2f}' for i,w in enumerate(words)))
