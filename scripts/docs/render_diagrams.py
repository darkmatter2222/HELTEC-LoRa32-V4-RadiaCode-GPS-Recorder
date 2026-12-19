"""Rebuild the README hero and logical signal map (matplotlib + Pillow).
The signal map is deliberately not a physical connector pin-order drawing.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/assets'
BG='#101923';PANEL='#1b2937';TEXT='#e9f0f5';MUTED='#a9becd';GOLD='#edbd59';GREEN='#63d3aa';BLUE='#76b6ed'
def box(ax,x,y,w,h,title,lines,color=GOLD):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.015,rounding_size=.16',fc=PANEL,ec='#35495b',lw=1.3))
 ax.text(x+.25,y+h-.44,title,color=color,fontsize=14,fontweight='bold',va='center')
 for i,l in enumerate(lines):ax.text(x+.25,y+h-.93-i*.39,l,color=TEXT,fontsize=10.8,va='center')
def arrow(ax,a,b,color=BLUE,label=None):
 ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=15,color=color,lw=2))
 if label: ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.15,label,color=color,fontsize=10,ha='center')
fig,ax=plt.subplots(figsize=(16,10),dpi=140,facecolor=BG);ax.set_facecolor(BG);ax.set_xlim(0,16);ax.set_ylim(0,10);ax.axis('off')
ax.text(.35,9.55,'V4.3 R2  /  CONNECTION MAP',color=TEXT,fontsize=25,fontweight='bold')
ax.text(.35,9.04,'Logical signals from the V4 firmware configuration • not connector pin order or wire colors',color=MUTED,fontsize=12)
box(ax,.35,5.3,4.5,3.15,'SUPPLIED GPS ACCESSORY',['GPS TX  →  ESP RX / GPIO39','GPS RX  ←  ESP TX / GPIO38','VCC + GND via board GNSS connector','Wake: GPIO40  ·  reset: GPIO42','PPS: GPIO41  ·  not used by recorder'],GREEN)
box(ax,5.7,5.3,4.7,3.15,'HELTEC WiFi LoRa32 V4.3 R2',['ESP32-S3  ·  16 MiB flash','2 MiB PSRAM  ·  dedicated V4 target','GPS rail: GPIO34 LOW = on','OLED rail: GPIO36 LOW = on','3.3 V logic; verify accessory pin labels'])
box(ax,11.25,5.3,4.4,3.15,'ONBOARD OLED + CONTROLS',['OLED SDA: GPIO17','OLED SCL: GPIO18  ·  reset: GPIO21','USER: GPIO0, active low','RESET: hardware reset switch','Already wired on the V4 board'],BLUE)
arrow(ax,(4.9,6.85),(5.65,6.85),GREEN)
arrow(ax,(10.45,6.85),(11.2,6.85),BLUE)
box(ax,.35,1.45,4.5,2.85,'POWER',['3.7 V nominal, single-cell battery','Use BAT connector; verify polarity','USB-C: power / charging / serial','Sense: GPIO1  ·  divider enable: 37'],GOLD)
box(ax,5.7,1.45,4.7,2.85,'ANTENNAS',['Wi-Fi + BLE: keep stock FPC assembled','GPS: accessory + matching GPS antenna','LoRa: optional U.FL → SMA bulkhead','Radio is disabled in this firmware'],GOLD)
box(ax,11.25,1.45,4.4,2.85,'RADIACODE DETECTOR',['Wireless BLE measurement link','No detector-to-board signal wires','Wi-Fi carries uploads to the server','Native tailnet transport is opt-in'],GREEN)
ax.plot([2.6,2.6,6.8],[4.35,4.8,4.8],color=GOLD,lw=2);arrow(ax,(6.8,4.8),(6.8,5.25),GOLD);ax.text(2.9,4.5,'Board power input',color=MUTED,fontsize=10)
ax.plot([13.4,13.4,9.4],[4.35,4.8,4.8],color=GREEN,lw=2);arrow(ax,(9.4,4.8),(9.4,5.25),GREEN);ax.text(11.5,4.5,'Wireless BLE',color=MUTED,fontsize=10)
ax.text(.35,.75,'CONNECTOR CHECK: use the V4.3 schematic and accessory labels before mating cables. Do not infer polarity from wire color.',color=GOLD,fontsize=11)
ax.text(.35,.28,'Firmware references: src/config.h · src/main.cpp · docs/MIGRATION.md     |     Physical board verification remains pending.',color=MUTED,fontsize=10)
fig.tight_layout(pad=.5)
for ext in ['png','svg']:fig.savefig(OUT/f'wiring-map.{ext}',facecolor=BG)
svg=OUT/'wiring-map.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
plt.close(fig)
# Hero uses the exact CAD render, passed as a checked-in transparent image.
fig=plt.figure(figsize=(16,6.5),dpi=150,facecolor=BG)
ax=fig.add_axes([.46,.04,.54,.92]);ax.imshow(Image.open(OUT/'case-render.png'));ax.axis('off')
fig.text(.055,.82,'HELTEC V4',fontsize=42,fontweight='bold',color=TEXT)
fig.text(.055,.70,'RADIACODE GPS RECORDER',fontsize=20,color=GOLD)
fig.text(.055,.54,'Capture locally.\nSync when connected.',fontsize=26,color=TEXT,linespacing=1.4)
fig.text(.055,.30,'BLE measurements  /  GPS tracks  /  Offline CSV',fontsize=12,color=MUTED)
fig.text(.055,.23,'16 MiB flash   ·   2 MiB PSRAM   ·   Native tailnet experiment',fontsize=11,color=MUTED)
fig.text(.055,.10,'V4.3 R2  •  PRE-RELEASE  •  ENCLOSURE FIT PROTOTYPE',fontsize=10,color=GOLD)
fig.savefig(OUT/'hero.png',facecolor=BG);plt.close(fig)
