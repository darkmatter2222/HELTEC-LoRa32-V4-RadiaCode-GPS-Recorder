from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'hardware/v4/rev-b/review'
canvas=Image.new('RGB',(2250,1050),'#111b25');d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(font,39);small=ImageFont.truetype(font,24)
d.text((55,35),'HELTEC V4 / REVISION B — GUIDED SIDE-LOADING CASE',font=f,fill='white')
d.text((55,105),'91 × 45 × 31.5 mm  |  Original V2 battery channel  |  Integral flexure buttons',font=small,fill='#e6b04d')
for i,(n,title) in enumerate([('closed','ROUNDED ENCLOSURE'),('carriage','RAILS + POSITIVE RETENTION'),('mount','ORIGINAL BALL + NEW CRADLE')]):
 im=Image.open(R/f'{n}.png').convert('RGB');im.thumbnail((720,710));x=25+i*745
 canvas.paste(im,(x+(720-im.width)//2,220+(710-im.height)//2));d.text((x+12,174),title,font=small,fill='white')
d.text((55,955),'CAD assembly review. Physical print fit, flexible cable routing and antenna reception remain to be checked.',font=small,fill='#b9cad8')
canvas.save(ROOT/'docs/assets/enclosure-gallery.png')
