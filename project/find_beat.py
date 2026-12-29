"""量音樂的速度並列出適合的進點。python find_beat.py 音樂.mp3 …   挑接近 120 BPM 的，把 BPM 和進點秒數填進 config.json"""
import sys,os,subprocess as sp,numpy as np
def go(p):
    a=np.frombuffer(sp.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","24000","-f","f32le","-"],stdout=sp.PIPE).stdout,np.float32); h=240; n_=len(a)//h-5
    X=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,1024)[::h][:n_]*np.hanning(1024),axis=1)); F=np.maximum(np.diff(np.log1p(20*X),axis=0),0).sum(1); F=np.maximum(F-np.convolve(F,np.ones(100)/100,"same"),0); t=np.arange(len(F))/100+.02
    b=np.arange(95,165,.02); s=np.array([abs((F*np.exp(-2j*np.pi*t*x/60)).sum()) for x in b])/F.sum(); k=np.argsort(-s)[:1][0]; bpm=b[k]
    T=60/bpm; ph=(np.angle((F*np.exp(2j*np.pi*t/T)).sum())/(2*np.pi)*T)%T; r=1/ (bpm/120)      # 變速後對 120
    E=np.sqrt(np.convolve(a**2,np.ones(2400)/2400,"same"))[::240]; e=lambda q:E[min(int(q*100),len(E)-1)]
    fl=lambda q:F[max(0,int(q*100)-5):int(q*100)+4].max(initial=0)
    best=[]
    for i in range(int((len(t)/100-9)/T)):
        q=ph+i*T; best.append((fl(q)+fl(q+3*T)+2.2*fl(q+6*T)+1.5*fl(q+8*T)+2*fl(q+12*T)+F.max()*1.2*np.log((e(q+6.6*T)+.01)/(e(q+5.3*T)+.01)),q))
    best.sort(reverse=True); return f"{os.path.basename(p)} BPM {bpm:.2f} 強度 {s[k]:.2f} 相位 {ph:.3f} 進點 "+" ".join(f"{q:.2f}({v/F.max():.1f})" for v,q in best[:4])
for x in sys.argv[1:] or sys.exit(__doc__): print(go(x),flush=True)
