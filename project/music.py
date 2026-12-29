"""python music.py 影片 輸出   音樂在 config.json 設定（檔案、進點秒數、原速 BPM，會變速到 120）；線稿那拍悶住，72 格顏色爆開時放出來"""
import sys,re,json,subprocess as sp,numpy as np
from scipy import signal as sg
import os,tempfile; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cardlib
V,O=sys.argv[1:3]; ST=float(cardlib.CFG["music_start"]); BPM=float(cardlib.CFG["music_bpm"]); SR=48000; N=192; D=N/24
M=cardlib.CFG["music"]
a=np.frombuffer(sp.run(["ffmpeg","-v","error","-ss",f"{ST:.3f}","-t","9","-i",M,"-af",f"atempo={120/BPM:.5f}","-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=sp.PIPE).stdout,np.float32).reshape(-1,2).astype(float)[:int(D*SR)]; t=np.arange(len(a))/SR*24
lo=sg.sosfiltfilt(sg.butter(3,500,"low",fs=SR,output="sos"),a,axis=0); w=np.interp(t,[0,59.5,60.5,71.3,71.8],[0,0,1,1,0])[:,None]; g=np.interp(t,[0,59.5,61,69,70.5,71.6,71.9],[.92,.92,.65,.65,.08,.08,1])[:,None]
n=np.random.default_rng(2).normal(0,1,len(a)); hi=sg.sosfiltfilt(sg.butter(2,[2000,9000],"band",fs=SR,output="sos"),n); up=np.interp(t,[60,71.5,71.9],[0,1,0])**2.5
x=(a*(1-w)+lo*w*1.1)*g+(hi*up*.04)[:,None]; q=(t-72)/24; b=np.where(q>=0,np.exp(-np.maximum(q,0)*4)*np.sin(2*np.pi*(48*q+8*(1-np.exp(-np.maximum(q,0)*14)))),0); x+=.12*b[:,None]
x*=np.interp(t,[0,.4,N-16,N-1],[0,1,1,0])[:,None]
W=os.path.join(tempfile.mkdtemp(),"music.wav"); from scipy.io import wavfile; wavfile.write(W,SR,(x/np.abs(x).max()*.8).astype(np.float32))
r=sp.run(["ffmpeg","-hide_banner","-i",W,"-af","loudnorm=I=-15:TP=-1.5:print_format=json","-f","null","-"],stderr=sp.PIPE).stderr.decode("utf8","ignore"); j=json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}",r).group())
G=-15-float(j["input_i"]); sp.check_call(["ffmpeg","-y","-v","error","-i",V,"-i",W,"-filter_complex",f"[1:a]volume={G:.2f}dB,alimiter=limit=0.72:attack=3:release=60:level=false[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",O]); print("配樂完成",j["input_i"],round(G,2))
