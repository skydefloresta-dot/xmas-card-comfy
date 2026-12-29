"""聖誕賀卡剪接。python film.py 輸出.mp4 [起格 迄格]   120 BPM、每拍 12 格、1080x1440、192 格"""
import os,sys,json,subprocess as sp,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
T=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1440; f32=np.float32
_c={}
def clip(k):
    if k not in _c:
        r=sp.run(["ffmpeg","-v","error","-i",f"{T}/clips/{k}.mp4","-vf","crop=1080:1440","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE).stdout
        _c.clear() if len(_c)>1 else 0; _c[k]=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
    return _c[k]
def fr(k,i):                                              # 可用小數格（只在慢動作時相鄰混合）
    c=clip(k); i=min(max(i,0),len(c)-1); return c[int(round(i))].astype(f32)
yy,xx=np.mgrid[0:H,0:W].astype(f32)
sm=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(max(t,0),1)); out=lambda t:1-(1-min(max(t,0),1))**3
def zoom(f,s,cx=W/2,cy=H/2,dx=0,dy=0,ang=0):
    k=1/s; c,n=np.cos(ang)*k,np.sin(ang)*k
    im=Image.fromarray(np.clip(f,0,255).astype(np.uint8)) if f.ndim==3 else Image.fromarray(f)
    q=im.transform((W,H),Image.AFFINE,(c,n,cx-c*(cx+dx)-n*(cy+dy),-n,c,cy+n*(cx+dx)-c*(cy+dy)),Image.BICUBIC); return np.asarray(q).astype(f32)
aa=lambda d:np.clip(d+.5,0,1)[...,None]
RED,GRN,CRM,INK,GLD=[np.array(c,f32) for c in ((176,8,14),(0,92,54),(244,232,208),(16,10,12),(222,164,48))]
# ---- 大色塊
def diag(a,b,off,ang): return a+(b-a)*aa((xx-W/2)*np.cos(ang)+(yy-H/2)*np.sin(ang)-off)
def tri(a,b,c,o1,a1,o2,a2): x=diag(a,b,o1,a1); m=aa((xx-W/2)*np.cos(a2)+(yy-H/2)*np.sin(a2)-o2); return x+(c-x)*m
def disc(bg,c,x,y,r): return bg+(c-bg)*aa(r-np.hypot(xx-x,yy-y))
def rays(a,b,cx,cy,n,ph=0): t=np.arctan2(yy-cy,xx-cx); r=np.hypot(xx-cx,yy-cy); return a+(b-a)*aa(np.sin(t*n+ph)*r/n)
def dots(a,b,s=38): u,v=(xx+yy)/1.4142,(xx-yy)/1.4142; d=np.hypot(u%s-s/2,v%s-s/2); return a+(b-a)*aa(np.clip((xx/W*.9+(1-yy/H)*.7-.55)*s*.62,0,s*.75)-d)
def check(a,b,x0,y0,x1,y1,s,bg): m=((xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1))[...,None]; c=(((xx-x0)//s+(yy-y0)//s)%2)[...,None]; return np.where(m,a+(b-a)*c,bg)
# ---- 去青藍底
def key(f):
    bg=np.median(f[20:200,20:300].reshape(-1,3),0); k=np.clip((f[...,2]-f[...,0]-70)/(.86*(bg[2]-bg[0])-70),0,1); k=np.where(f[...,2]>f[...,1]*1.02,k,0)[...,None]
    a=1-k; c=np.clip((f-k*bg)/np.maximum(a,.25),0,255); c[...,2]=np.minimum(c[...,2],np.maximum(c[...,0],c[...,1]))
    ed=nd.gaussian_filter(a[...,0],3.0)<.985; R,G_,B=c[...,0],c[...,1],c[...,2]                 # 邊緣殘留的青藍：不是大衣綠的就換成描邊的米白
    q=ed&(a[...,0]>.02)&(B>R-4)&~((G_>B*1.22)&(G_>R*1.3))&(B>45)&~nd.binary_dilation(nd.binary_opening((a[...,0]>.98)&(G_>B*1.2)&(G_>R*1.3)&(G_>60)),iterations=9); q=nd.gaussian_filter(nd.binary_dilation(q,iterations=1).astype(f32),.8)[...,None]*ed[...,None]
    return c*(1-q)+np.array([250,240,226],f32)*q,a
def comp(k,i,bg,s,cx,cy,dx=0,dy=0,stick=True,sil=None):
    c,a=key(fr(k,i)); a2=zoom(np.repeat(a*255,3,2),s,cx,cy,dx,dy)[...,:1]/255; c2=zoom(c*a,s,cx,cy,dx,dy)
    if sil is not None: return bg*(1-a2)+sil*a2
    if stick: o=np.clip(nd.gaussian_filter(a2[::2,::2,0],2.6)*9-.9,0,1); o=np.asarray(Image.fromarray((o*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(f32)[...,None]/255; bg=bg*(1-o)+np.array([252,247,236],f32)*o
    return bg*(1-a2)+c2

sys.path.insert(0,T); from title import glyphs,CRM as TXT
import cardlib
_r=np.random.default_rng(5); P=[(_r.uniform(0,1),_r.uniform(0,1),_r.uniform(.25,1)**1.6,_r.uniform(0,6.3),_r.uniform(-.0015,.0015),_r.uniform(.001,.0045)) for _ in range(90)]
def gold(f,n,amt,face=None):                              # 金粉與小星芒（程式畫），避開臉
    L=np.zeros((H,W),f32); im=Image.fromarray(L); d=ImageDraw.Draw(im)
    for x,y,z,a,vx,vy in P[:amt]:
        X=((x+vx*n)%1)*W; Y=((y-vy*n)%1)*H; t=.5+.5*np.sin(a+n*.33); R=(4+20*z)*t
        if face and ((X-face[0])/face[2])**2+((Y-face[1])/face[3])**2<1 or R<2: continue
        q=R*.16; d.polygon([(X,Y-R),(X+q,Y-q),(X+R,Y),(X+q,Y+q),(X,Y+R),(X-q,Y+q),(X-R,Y),(X-q,Y-q)],fill=.95)
    a=np.asarray(im); g=np.clip(nd.gaussian_filter(a,.8)+.9*nd.gaussian_filter(a,7),0,1)[...,None]; return f+(np.array((255,232,160),f32)-f)*g
EY=[3]*12+[10,12,13,15,18,20,20,20,16,14,12,11,10,8]+[4]*10
def s_eye(u):                                             # 0–35 單眼：光帶一直動、12 起全眨一下、最後飛出
    f=zoom(fr("eye",EY[u]),1.0+.006*u,540,670); w=sm((u+2)/20); q=max(0,u-27)/8
    an=np.radians(80-73*w-.7*max(0,u-15)); ex=545-15*w+5*max(0,u-15); hw=170+130*w+1900*q**2.2
    d=(xx-ex)*np.cos(an)+(yy-660)*np.sin(an); m=np.clip((hw-np.abs(d))/36+.5,0,1); m=(m*m*(3-2*m))[...,None]; return f*(m+(1-m)*np.array([.27,.23,.29],f32))
def s_block(u):                                           # 36–59 大色塊；最後金球衝向鏡頭蓋滿
    if u<6: return comp("bust",2+u*.6,tri(RED,GLD,CRM,120,.4,430,-.6),1.12*(1+.05*(1-.6**u)),545,420,-5,70)
    if u<12: v=u-6; return comp("bust",8+v*.6,check(INK,CRM,0,960,W,H,120,diag(GRN,CRM,150,.5)),1.75*(1+.04*(1-.6**v)),545,350,0,230)
    v=u-12; s=1.12+.02*v+5.2*max(0,(v-4)/7)**2.6; k=min(1,max(0,(v-4)/5)); f=comp("throw",21,rays(CRM,GLD,525,795,11,.2+v*.02) if v<6 else rays(GRN,GLD,525,795,11,.2+v*.02),s,525,795,15*(1-k),20-95*k); return f
def s_bloom(u):                                           # 60–95 鉛筆線稿一拍 → 72 起顏色從她背後暈開
    i=np.interp(u,[0,11,12,28,35],[0,12,15,35,46]); f=zoom(fr("bloom",i),1.0+.0018*u+.05*.6**max(0,u-12)*(u>=12),540,420); return gold(f,u*2,int(np.interp(u,[14,24],[0,45])),(545,340,270,280))
def s_spin(u):                                            # 96–143 轉一整圈、裙襬飛揚、大衣蓋滿
    i=np.interp(u,[0,15,36,46,47],[1,21,46,54,55]); return gold(zoom(fr("spin",i),1.0+.05*.6**u+.0015*u,540,560),u*2+70,45 if u<42 else 20,(545,300,230,240) if u<44 else None)
_G=None; LD=cardlib.CFG["logo_dir"]; LG=bool(LD); LF=sorted(x for x in os.listdir(LD) if x.lower().endswith(".png")) if LG else []
def logo(f,u):                                            # config.json 填了 logo_dir：LOGO 透明 PNG 序列 當第五個字，接在「樂」後面，左右轉動
    im=Image.open(f"{LD}/{LF[(2*u)%len(LF)]}").convert("RGBa").resize((172,172),Image.LANCZOS)
    a=np.asarray(im).astype(f32); k=min(1,(u+1)/3); y=1205-86+int(60*(1-out((u+1)/6))); x=934-86; f=f.copy(); r=f[y:y+172,x:x+172]; r[:]=r*(1-a[...,3:]/255*k)+a[...,:3]*k; return f
def s_card(u):                                            # 144–191 金框賀卡 → 聖誕快樂 → 眨眼
    global _G; _G=_G or (glyphs([146,343,540,737],188) if LG else glyphs()); z=out(u/12); s=1+1.5*(1-z)+.0004*u
    i=np.interp(u,[0,24,29,34,39],[0,0,10,10,0]); f=gold(zoom(fr("card",i),s,527,331,0,250*(1-z)),u*1.5+200,40,(527,331,230+200*(1-z),240+200*(1-z)))
    for g,t in zip(_G,(6,9,12,15)):
        if u>=t: q=out((u-t+1)/6); a=np.roll(g,int(60*(1-q)),0)[...,None]*min(1,(u-t+1)/3); f=f*(1-a)+TXT*a
    return logo(f,u-18) if LG and u>=18 else f
SEQ=[(0,36,s_eye),(36,24,s_block),(60,36,s_bloom),(96,48,s_spin),(144,48,s_card)]
if __name__=="__main__":
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,192)
    p=sp.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1440","-r","24","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-crf","14","-preset","medium","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",sys.argv[1]],stdin=sp.PIPE)
    g=np.random.default_rng(1); GR=[nd.gaussian_filter(g.normal(0,1,(H,W)),.8)[...,None]*3 for _ in range(4)]
    for s0,l,fn in SEQ:
        for u in range(l):
            if a<=s0+u<b: p.stdin.write(np.clip(fn(u)+GR[(s0+u)//2%4],0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print("完成",b-a)
