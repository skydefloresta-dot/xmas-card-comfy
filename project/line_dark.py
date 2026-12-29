"""把鉛筆線加深，人物（含黑靴）保留原本彩色。python line_dark.py 線稿.png 輸出.png"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
A,B=sys.argv[1:3]
f=np.asarray(Image.open(A).convert('RGB')).astype(float); G=nd.gaussian_filter
her=nd.binary_opening(f.max(2)-f.min(2)>26,iterations=2); lb,n=nd.label(nd.binary_closing(her,iterations=6)); sz=nd.sum(her,lb,range(1,n+1))
her=nd.binary_dilation(nd.binary_fill_holes(lb==1+int(np.argmax(sz))),iterations=3); m=G(her.astype(float),1.5)[...,None]
g=f.mean(2); d=np.clip((G(g,60)-g)*3.6+(255-G(g,60))*.5,0,205)
o=np.clip(f*m+(np.array((250,246,238.))-d[...,None]*np.array((.92,.93,.94)))*(1-m),0,255).astype('uint8').astype(float)
b=nd.binary_dilation(nd.binary_closing(nd.binary_opening(g<115,iterations=2),iterations=8),iterations=2); m=G(b.astype(float),1.2)[...,None]   # 黑靴沒有彩度，另外補回
Image.fromarray((o*(1-m)+f*m).astype('uint8')).save(B)
