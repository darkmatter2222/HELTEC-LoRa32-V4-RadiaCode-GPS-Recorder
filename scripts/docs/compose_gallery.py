from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
R=ROOT/'docs/assets/.render-work'
fig,axes=plt.subplots(1,3,figsize=(19,9),dpi=150,facecolor='#111923')
for ax,name,title in zip(axes,['closed','exploded','mount'],['ENCLOSURE','EXPLODED PACKING','EXISTING CAR MOUNT']):
 ax.set_facecolor('#111923');ax.imshow(Image.open(R/f'v4-{name}.png'));ax.axis('off');ax.set_title(title,color='white',fontsize=17,pad=12)
fig.suptitle('HELTEC V4  /  CAD FIT PROTOTYPE',color='white',fontsize=25,y=.94)
fig.text(.5,.86,'75 × 41 × 29 mm body  •  78 mm with LoRa boss  •  Captive USER + recessed RESET buttons',ha='center',color='#b9c7d3',fontsize=13)
fig.text(.5,.14,'Gold: bezel / GPS envelope    Green: board envelope    Blue: battery envelope    Gray: tray, deck and original mount',ha='center',color='#b9c7d3',fontsize=12)
fig.text(.5,.08,'Rendered from actual CAD meshes. Battery, GPS and switch dimensions remain unconfirmed. Electronics shown as packing blocks.',ha='center',color='#f0be66',fontsize=12)
fig.subplots_adjust(left=.01,right=.99,bottom=.20,top=.81,wspace=.01)
fig.savefig(ROOT/'docs/assets/enclosure-gallery.png',facecolor=fig.get_facecolor())
