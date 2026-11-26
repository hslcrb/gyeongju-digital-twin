"""Compare equal camera projections on the ±0.62 m surface shoulders. No image edits."""
from PIL import Image
from statistics import median
import json,sys,math
pos,before,after=sys.argv[1:4];r=json.load(open(pos));A=Image.open(before).convert('RGB');B=Image.open(after).convert('RGB')
assert A.size==B.size==(1080,740) and len(r)==25
def luminance(img,px):
 x,y=(round(k) for k in px)
 return sum(sum(a*b for a,b in zip(img.getpixel((x+i,y+j)),(.2126,.7152,.0722))) for i in range(-2,3) for j in range(-2,3))/25
S0=[];S1=[]
for p,q in r:
 S0.append(abs(luminance(A,p)-luminance(A,q)))
 S1.append(abs(luminance(B,p)-luminance(B,q)))
print(json.dumps({'sameRayShoulderPairs':len(S0),'seamContrastOnRenderedJpegMedian8bit':[median(S0),median(S1)],'max8bit':[max(S0),max(S1)],'scope':'CYcles test lighting only, no scene/browser appearance claim'},ensure_ascii=False))
assert median(S1)<.55*median(S0)
