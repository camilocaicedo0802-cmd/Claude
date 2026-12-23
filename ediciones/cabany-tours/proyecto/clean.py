import subprocess,numpy as np,cv2,os,sys,onnxruntime as ort,time
S='/tmp/claude-0/s/667985065710/scratchpad/t'
def frames(f,ss,d,fps=30,w=720,h=1280):
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',f,'-vf',f'fps={fps},scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
so=ort.SessionOptions(); so.intra_op_num_threads=2
sess=ort.InferenceSession(f'{S}/lama/lama_fp32.onnx',so,providers=['CPUExecutionProvider'])
def lama(img,mask):
    x=img[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255; m=(mask>0).astype(np.float32)[None,None]
    o=sess.run(None,{'image':x,'mask':m})[0][0].transpose(1,2,0)
    if o.max()<=1.5: o=o*255
    return np.clip(o,0,255).astype(np.uint8)[...,::-1]
def inpaint(fr,mask,tiles):
    fr=fr.copy(); mk=mask.copy()
    for x,y in tiles:
        c=fr[y:y+512,x:x+512]; m=mk[y:y+512,x:x+512]
        o=lama(c,m); a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),1.2)[...,None]; a=np.maximum(a,(m>0)[...,None])
        fr[y:y+512,x:x+512]=(c*(1-a)+o*a).astype(np.uint8); mk[y:y+512,x:x+512]=0
    return fr
a=frames(f'{S}/src/i5026.mov',0.3,9.8,6).min(0).min(-1); M1=np.zeros((1280,720),np.uint8); M1[600:680]=(a[600:680]>95)*255; M1[:,:70]=0; M1[:,650:]=0
M1[636:666,600:646]=255; M1=cv2.dilate(M1,np.ones((9,9),np.uint8)); M1[:598]=0; M1[672:]=0
b=frames(f'{S}/src/tour2.mp4',0.8,3.9,8).min(0).min(-1); M2=np.zeros((1280,720),np.uint8); M2[580:690]=(b[580:690]>60)*255; M2[:,:95]=0; M2[:,635:]=0; M2=cv2.dilate(M2,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); M2=np.roll(M2,1,0)
cv2.imwrite(f'{S}/peek/masks.png',np.vstack([M1[580:690],M2[560:710]]))
J={'terr':('i5026.mov',5.95,0.47,M1),'ridge':('i5026.mov',6.47,0.47,M1),'cross':('i5026.mov',8.0,0.44,M1),'view2':('i5026.mov',8.5,0.47,M1),'walk':('i5026.mov',9.06,1.33,M1),'view1':('i5026.mov',4.03,1.1,M1),
 'flag':('tour2.mp4',0.83,1.6,M2),'table':('tour2.mp4',2.6,0.04,M2),'cape':('tour2.mp4',3.45,0.04,M2)}
for n in sys.argv[1:]:
    f,ss,d,M=J[n]; o=f'{S}/clean/{n}'; os.makedirs(o,exist_ok=True); fr=frames(f'{S}/src/{f}',ss,d); t=time.time()
    for i,x in enumerate(fr):
        cv2.imwrite(f'{o}/{i:04d}.png',inpaint(x,M,[(20,380),(200,380)]))
    print(n,len(fr),round(time.time()-t,1),flush=True)
