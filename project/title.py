"""片尾四個字：米白、微做舊。字的內容和字型在 config.json 改"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cardlib
def font():
    n=cardlib.CFG["font"]; ds=["",r"C:\Windows\Fonts",os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts"),"/Library/Fonts",os.path.expanduser("~/Library/Fonts")]
    for d in ds:
        p=os.path.join(d,n) if d else n
        if os.path.exists(p): return p
    sys.exit(f"找不到字型 {n}：請安裝，或在 config.json 的 font 改成別的字型檔")
W,H=1080,1440; X=[172,417,663,908]; Y=1205; SZ=232
def glyphs(X=X,SZ=SZ):
    ft=font(); F=ImageFont.truetype(ft,SZ,index=0); G=[]
    no=lambda s,k:(lambda n:n/n.std())(nd.gaussian_filter(np.random.default_rng(k).normal(0,1,(H,W)),s)); age=1-.6*np.clip((no(1.2,4)+no(3,5)*.8+no(40,3)*.7-2.3)*2,0,1)
    for c,x in zip(cardlib.CFG["title"],X):
        b=F.getbbox(c); im=Image.new("L",(W,H)); ImageDraw.Draw(im).text((x-(b[0]+b[2])/2,Y-(b[1]+b[3])/2),c,font=F,fill=255); G.append((np.asarray(im)/255.*age).astype(np.float32))
    return G
CRM=np.array((250,236,208),np.float32)
