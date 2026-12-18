"""The hero art: Hokusai's print with a new sky. Paper takes the sky's colour, the plank and the top sawyer keep theirs.
Source: In the Mountains of Totomi Province, The Met, CC0, file DP140987 on Wikimedia Commons (1976 px wide).
By hand, not part of any build: `uv run --with pillow --with numpy --with scipy python3 tools/hero-art.py DP140987.jpg`"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

def grade(im):
    """Trim the mount, balance the yellowed paper to a cool white, leave the orange ink alone, add a little colour."""
    a=np.asarray(im.convert('RGB').crop((62,54,1914,1262))).astype(float)/255
    wb=np.clip(a*(np.array([238,244,250])/np.array([226,206,178])),0,1)
    warm=(a[...,0]>=a[...,1])&(a[...,1]>=a[...,2]); m=np.clip((a[...,0]-a[...,1]-.13)/.10,0,1)*warm
    m=nd.gaussian_filter(m,1.5)[...,None]; o=wb*(1-m)+a*m; g=o.mean(2,keepdims=True)
    return np.clip((np.clip(g+(o-g)*1.28,0,1)-.5)*1.10+.5,0,1)

a=grade(Image.open(sys.argv[1])); H,W,_=a.shape; k=W/1300
blur=lambda m,r: nd.gaussian_filter(m.astype(float),r)
# the title box and signature go: they would sit under the tiles. Refill with the clear sky beside them, row by row
x0,x1,y1=int(28*k),int(134*k),int(256*k)
row=nd.gaussian_filter1d(np.median(a[:y1,int(140*k):int(196*k)],axis=1),6,axis=0)
grain=a[:y1,int(138*k):int(138*k)+60]; grain=grain-grain.mean((0,1))
f=np.zeros((H,W)); f[:y1,x0:x1]=1; f=np.clip(blur(f,5)*1.0,0,1)[...,None]
fill=a.copy(); fill[:y1,:]=row[:,None,:]; a=a*(1-f)+fill*f
# plank and poles: strong orange, closed over their own ink lines
r,g,b=a[...,0],a[...,1],a[...,2]
wood=(r-g>.16)&(g>b-.02)&(r>.55); wood=nd.binary_closing(wood,iterations=int(7*k)); wood=nd.binary_opening(wood,iterations=3)
lab,n=nd.label(wood); size=nd.sum(wood,lab,range(1,n+1)); wood=np.isin(lab,[i+1 for i,s in enumerate(size) if s>2500])
# the top sawyer: a loose outline, minus the paper that reaches its edge
poly=[(608,282),(640,178),(632,150),(662,130),(712,130),(772,158),(786,226),(766,246),(776,300),(792,346),(762,368),(742,318),(694,304),(688,232),(668,214),(650,276)]
im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([(x*k,y*k) for x,y in poly],fill=255); pm=np.asarray(im)>0
paper=pm&(a.min(2)>.50)&(a[...,0]-a[...,2]<.10); lp,n=nd.label(paper); edge=pm&~nd.binary_erosion(pm,iterations=3)
man=pm&~np.isin(lp,np.unique(lp[edge&paper]))
legs=Image.new('L',(W,H)); d=ImageDraw.Draw(legs)
for part in ([(343,408),(366,391),(410,404),(426,432),(426,456),(372,460),(346,438)],[(428,408),(518,404),(520,445),(502,500),(500,542),(482,553),(462,502),(430,450)]):
    d.polygon([(820+x/2,120+y/2) for x,y in part],fill=255)
man|=np.asarray(legs)>0
keep=np.clip(blur(wood|man,1.2),0,1)[...,None]
# the sky
stops=[(0,'0c1f47'),(.10,'102a5e'),(.20,'1c4f95'),(.30,'3c86c8'),(.40,'84bce6'),(.50,'cfe6f6'),(.60,'ffffff'),(1,'ffffff')]
hexc=lambda h:[int(h[i:i+2],16)/255 for i in (0,2,4)]
y=np.linspace(0,1,H); sky=np.stack([np.interp(y,[s[0] for s in stops],[hexc(s[1])[c] for s in stops]) for c in range(3)],1)
sky=nd.gaussian_filter1d(sky,28*k,axis=0,mode='nearest'); night=np.array(hexc('0c1f47')); sky3=sky[:,None,:]
ss=lambda lo,hi: (lambda t:t*t*(3-2*t))(np.clip((y-lo)/(hi-lo),0,1))[:,None,None]
# the print's own blue bands at the top would double up with the new sky: lift them to paper there
paperness=1-ss(.0,.24); lum=a.max(2,keepdims=True); bandfix=np.clip(a+(1-lum)*0,0,1)
blueband=((b>r+.04)&(y[:,None]<.2))[...,None]*paperness*np.clip(blur(1-(wood|man),2),0,1)[...,None]
rowc=nd.gaussian_filter1d(np.median(a[:,int(420*k):int(600*k)],axis=1),4,axis=0)[:,None,:]
flat=np.clip(a/np.maximum(rowc,.2),0,1); ink=a*(1-blueband)+flat*blueband
fade=ss(.0,.16)                       # ink arrives out of the dark
ground=sky3*(1-fade+fade*ink)
lit=ss(.0,.30); obj=night*(1-lit)+a*lit   # the wood comes into the light a little sooner than the day does
objv=ss(.0,.10)
out=ground*(1-keep*objv)+obj*keep*objv
out=np.clip(out+np.random.default_rng(1).normal(0,.004,(H,W,1)),0,1)   # a little grain, so the long gradient never bands
o=Image.fromarray((out*255+.5).astype('uint8')); 
D='site/art'; o.save(D+'/sawyers.webp',quality=86,method=6); o.resize((1100,round(1100*H/W)),Image.LANCZOS).save(D+'/sawyers-small.webp',quality=82,method=6)
