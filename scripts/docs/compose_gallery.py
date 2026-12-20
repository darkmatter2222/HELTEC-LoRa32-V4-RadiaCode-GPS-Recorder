from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'hardware/v4/rev-c/review'
canvas=Image.new('RGB',(2250,1050),'#111b25');d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(font,39);small=ImageFont.truetype(font,24)
d.text((55,35),'HELTEC V4 / REVISION C.1 — GUIDED SIDE-LOADING CASE',font=f,fill='white')
d.text((55,105),'97 × 43 × 27.2 mm maximum  |  Original V2 battery channel  |  Integral flexure buttons',font=small,fill='#e6b04d')
for i,(n,title) in enumerate([('closed','ROUNDED ENCLOSURE'),('carriage','RAILS + POSITIVE RETENTION'),('mount','ORIGINAL BALL + NEW CRADLE')]):
 im=Image.open(R/f'{n}.png').convert('RGB');im.thumbnail((720,710));x=25+i*745
 canvas.paste(im,(x+(720-im.width)//2,220+(710-im.height)//2));d.text((x+12,174),title,font=small,fill='white')
d.text((55,955),'CAD assembly review. Physical print fit, flexible cable routing and antenna reception remain to be checked.',font=small,fill='#b9cad8')
canvas.save(ROOT/'docs/assets/enclosure-gallery.png')

# Compare printed B and compact C at the identical camera scale.
if all((R/(n+'.png')).exists() for n in ('comparison-old','comparison-new')):
    comp=Image.new('RGB',(2000,870),'#f5f6f7');draw=ImageDraw.Draw(comp)
    label=ImageFont.truetype(font,30);detail=ImageFont.truetype(font,23)
    for i,(n,title,dim) in enumerate([('comparison-old','PRINTED REVISION B','91 × 45 × 31.5 mm'),('comparison-new','REVISION C.1','97 × 43 × 27.2 mm maximum')]):
        p=R/(n+'.png');pic=Image.open(p).convert('RGB').resize((1000,700));comp.paste(pic,(i*1000,100))
        draw.text((i*1000+50,28),title,font=label,fill='#243747');draw.text((i*1000+50,70),dim,font=detail,fill='#41586a');p.unlink()
    draw.text((50,817),'Same scale and camera • Local wire pocket + LoRa stand-off • Original battery channel retained',font=detail,fill='#243747')
    comp.quantize(colors=256).save(R/'comparison.png',optimize=True)
