import cv2,numpy as np,glob,os,subprocess,sys
S='/tmp/claude-0/s/667985065710/scratchpad/t'
def ridge():
    R=[]
    for i in range(1,361):
        im=cv2.imread(f'{S}/clips/drone/{i:04d}.jpg'); s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255; b,g,r=cv2.split(s)
        m=((b>.84*r)&(s.max(-1)>.42)).astype(np.uint8); m[200:]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        R.append([np.argmax(np.append(m[:,x],0)==0) for x in range(270)])
    R=np.array(R,np.float32); R=np.array([cv2.medianBlur(x.reshape(1,-1),5)[0] for x in R]); R=cv2.GaussianBlur(R,(1,9),0) if 0 else cv2.blur(R,(3,7))
    np.save(f'{S}/work/ridge.npy',R*4); print('ridge',R.shape,R[0][::30]*4)
def car():
    os.makedirs(f'{S}/clips/car',exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-t','9','-i',f'{S}/src/i5982.mp4','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    n=0; w,h=1512,2688; kx=[(0,.695),(110,.81),(193,.815),(248,.90),(270,.94)]; ky=[(0,.645),(110,.662),(193,.685),(248,.712),(270,.735)]
    cw=640; ch=int(cw*16/9)
    while True:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        f=np.frombuffer(b,np.uint8).reshape(h,w,3); x=np.interp(n,*zip(*kx))*w; y=np.interp(n,*zip(*ky))*h
        x0=int(np.clip(x-cw*.5,0,w-cw)); y0=int(np.clip(y-ch*.56,0,h-ch)); n+=1
        c=cv2.resize(f[y0:y0+ch,x0:x0+cw],(1080,1920),interpolation=cv2.INTER_LANCZOS4); c=cv2.addWeighted(c,1.6,cv2.GaussianBlur(c,(0,0),2.2),-.6,0); cv2.imwrite(f'{S}/clips/car/{n:04d}.jpg',c,[1,93])
    print('car',n)
def photos():
    import onnxruntime as ort
    sys.argv=['x']; exec(open(f'{S}/work/clean.py').read().split("J={")[0],globals())
    M=cv2.dilate(M2,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); M=np.maximum(M,np.roll(M,6,0))
    fr=frames(f'{S}/src/tour2.mp4',2.6,.04)[0]; o=inpaint(fr,M,[(20,380),(200,380)]); cv2.imwrite(f'{S}/clean/table2.png',o)
    so=ort.SessionOptions(); so.intra_op_num_threads=2; s=ort.InferenceSession(f'{S}/sr/sr.onnx',so,providers=['CPUExecutionProvider'])
    def up(im,ov=8):
        h,w=im.shape[:2]; st=128-2*ov; H=int(np.ceil(h/st))*st; W=int(np.ceil(w/st))*st
        p=cv2.copyMakeBorder(im,ov,H-h+ov,ov,W-w+ov,cv2.BORDER_REFLECT_101)[...,::-1].astype(np.float32)/255; out=np.zeros((H*4,W*4,3),np.float32)
        for y in range(0,H,st):
            for x in range(0,W,st):
                q=s.run(None,{'image':p[y:y+128,x:x+128].transpose(2,0,1)[None]})[0][0].transpose(1,2,0); out[y*4:(y+st)*4,x*4:(x+st)*4]=q[ov*4:-ov*4,ov*4:-ov*4]
        return np.clip(out[:h*4,:w*4,::-1]*255,0,255).astype(np.uint8)
    g=frames(f'{S}/src/tour2.mp4',0.05,.04)[0]; os.makedirs(f'{S}/site/img',exist_ok=True)
    mix=lambda im:cv2.addWeighted(up(im),.75,cv2.resize(im,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4),.25,0)
    for n,im in (('plate1',g[4:636,2:356]),('sunrise',g[4:636,364:718]),('plate2',g[644:1276,364:718]),('dawn',g[644:1276,2:356])):
        cv2.imwrite(f'{S}/site/img/{n}.jpg',cv2.resize(mix(im),(0,0),fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,94])
    for n,im in (('table',o),('cape',cv2.imread(f'{S}/clean/cape/0000.png'))): cv2.imwrite(f'{S}/site/img/{n}.jpg',cv2.resize(mix(im),(1350,2400),interpolation=cv2.INTER_AREA),[1,94])
    print('photos')
globals()[sys.argv[1]]()
