# Klatka 1280x720 z kodem EAN-13 (atrapa aparatu do test55)
import sys
from PIL import Image, ImageDraw
L={'0':'0001101','1':'0011001','2':'0010011','3':'0111101','4':'0100011','5':'0110001','6':'0101111','7':'0111011','8':'0110111','9':'0001011'}
G={k:''.join('1' if c=='0' else '0' for c in v)[::-1] for k,v in L.items()}
R={k:''.join('1' if c=='0' else '0' for c in v) for k,v in L.items()}
P=['LLLLLL','LLGLGG','LLGGLG','LLGGGL','LGLLGG','LGGLLG','LGGGLL','LGLGLG','LGLGGL','LGGLGL']
def ean(code):
    par=P[int(code[0])]; bits='101'
    for i,d in enumerate(code[1:7]): bits+= (L if par[i]=='L' else G)[d]
    bits+='01010'
    for d in code[7:]: bits+=R[d]
    return bits+'101'
code=sys.argv[1]; out=sys.argv[2]
bits=ean(code); W,H=1280,720; m=5
img=Image.new('RGB',(W,H),(200,190,170)); d=ImageDraw.Draw(img)
bw=len(bits)*m+40*m; x0=(W-bw)//2; d.rectangle([x0,200,x0+bw,520],fill='white')
for i,b in enumerate(bits):
    if b=='1': d.rectangle([x0+20*m+i*m,230,x0+20*m+i*m+m-1,480],fill='black')
img.save(out)
