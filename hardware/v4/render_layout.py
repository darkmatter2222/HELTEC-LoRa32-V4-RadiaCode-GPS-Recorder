"""Dimensioned packing diagram; no photographic geometry or inferred measurements."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
R=Path(__file__).resolve().parent
p=json.loads((R/'layout.json').read_text())
fig,ax=plt.subplots(figsize=(10,5),dpi=160)
fig.patch.set_facecolor('#111820');ax.set_facecolor('#111820')
ax.add_patch(FancyBboxPatch((-37.5,-20.5),75,41,boxstyle='round,pad=0,rounding_size=2',fc='#29343f',ec='#e0e6ed',lw=2))
bL,bW,_=p['battery_mm']
ax.add_patch(Rectangle((-bL/2,-bW/2),bL,bW,fill=False,ec='#78aef0',lw=2,ls='--'))
ax.add_patch(Rectangle((-35,-12.7),51.7,25.4,fc='#245844',ec='#8ce1a5'))
ax.text(-9,0,'V4 + stock display bracket\nKeep Wi-Fi FPC assembled',ha='center',va='center',color='white',fontsize=11)
gL,gW,_=p['gps_carrier_mm']
ax.add_patch(Rectangle((17,-gW/2),gL,gW,fc='#765c20',ec='#efc657'))
ax.text(26,0,'GPS*',ha='center',va='center',color='white',fontsize=12)
ax.annotate('USB',xy=(-37.5,0),xytext=(-46,0),ha='center',va='center',color='white',arrowprops={'arrowstyle':'->','color':'white'})
for y,label in [(p['button_y'],'USER*'),(-p['button_y'],'RESET*')]:
 ax.plot(p['button_x'],y,'o',color='#f1c75b',ms=7)
 ax.text(p['button_x']+3,y,label,color='white',fontsize=8,va='center')
ax.annotate('',xy=(-37.5,25),xytext=(37.5,25),arrowprops={'arrowstyle':'|-|','color':'white'})
ax.text(0,26,'75 mm case / 78 mm including optional LoRa boss',ha='center',color='white',fontsize=10)
ax.annotate('',xy=(42,-20.5),xytext=(42,20.5),arrowprops={'arrowstyle':'|-|','color':'white'})
ax.text(44,0,'41 mm',va='center',rotation=90,color='white')
ax.text(0,-26,'Rear battery envelope*: 65 × 36 × 10 mm   |   Total case depth: 29 mm',ha='center',color='#9bc6ff',fontsize=10)
ax.text(0,-32,'* Unmeasured placeholders. Fit prototype only — measure before final print.',ha='center',color='#f4bd62',fontsize=10)
ax.set_xlim(-50,50);ax.set_ylim(-35,32);ax.set_aspect('equal');ax.axis('off')
fig.suptitle('V4 packing study · existing car mount retained',color='white',fontsize=16)
fig.tight_layout();fig.savefig(R/'layout_PROTOTYPE.png',facecolor=fig.get_facecolor())
