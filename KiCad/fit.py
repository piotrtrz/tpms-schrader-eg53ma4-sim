"""Generate the B3 A4 paper jig, with hole centres taken from the plated drill file."""
import re
from pathlib import Path
from zipfile import ZipFile
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

base = Path(__file__).resolve().parents[1]
for name, suffix in [('Sans',''),('Bold','-Bold')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suffix+'.ttf'))
c = Canvas(str(base/'Dokumentacja/Fit_B3.pdf'), pagesize=(210*mm,297*mm))
c.setTitle('Studio B3.3 • przymiar RED i BLUE')
c.scale(mm,mm)
ink, muted, red, blue = '#122e41','#465f71','#af3035','#145d9f'


def label(x,y,t,size=3.2,font='Sans',color=ink,center=False):
    c.setFillColor(color)
    c.setFont(font,size)
    if center:
        c.drawCentredString(x,297-y,t)
    else:
        c.drawString(x,297-y,t)


def box(x,y,w,h,stroke=ink,fill=None):
    c.setStrokeColor(stroke)
    if fill:
        c.setFillColor(fill)
    c.rect(x,297-y-h,w,h,fill=int(bool(fill)))


def line(x,y,end,v,color=ink):
    c.setStrokeColor(color)
    c.line(x,297-y,end,297-v)


with ZipFile(base/'JLCPCB/FAB_B3_DFM.zip') as archive:
    drill = archive.read('Studio-PTH.drl').decode()
tools = dict(re.findall(r'^(T[0-9]+)C([0-9.]+)', drill, re.M))
groups = {red:[],blue:[]}
for row in drill.splitlines():
    if row in tools:
        d = float(tools[row])
    elif hit := re.fullmatch(r'X([0-9.]+)Y([-0-9.]+)', row):
        x,y = map(float,hit.groups())
        if 102 < x < 115 and -104 < y < -96 and d in (.75,1.05):
            groups[red if d==.75 else blue].append((x-100,-y-80,d))
assert all(len(p)==8 for p in groups.values())

label(15,17,'TPMS   /   STUDIO B3.3                                     KONTROLA PRZED PRODUKCJĄ',3.3,'Bold',muted)
label(15,31,'Dwa złącza, jeden moduł',7.4,'Bold')
label(15,40,'Widok z góry. USB-C na dole, sprężyna u góry. Wybierz J4 albo J5.',3.7)
c.setLineWidth(.3)
for i,(color,name,desc,lines) in enumerate([
    (red,'J4    RED    /    AS07-M1101S','1 × 8    •    raster 1,27 mm    •    otwory Ø 0,75 mm',
     ['Od lewej, od kwadratowego pola 1','3V3   GDO0   CSN   SCK   MOSI   MISO   GDO2   GND']),
    (blue,'J5    BLUE    /    E07-M1101D','2 × 4    •    raster 2,54 mm    •    otwory Ø 1,05 mm',
     ['2  3V3         4  CSN          6  MOSI         8  GDO2','1  GND        3  GDO0       5  SCK           7  MISO'])]):
    x = 15+i*94
    label(x,55,name,4.2,'Bold',color)
    label(x,62,desc,3.05)
    for j in range(8):
        px = x+7+(j if not i else j//2*2)*10
        py = 86 if not i else 95-j%2*20
        c.setFillColor(color)
        if not j:
            box(px-4,py-4,8,8,color,color)
        else:
            c.circle(px,297-py,4,fill=1,stroke=0)
        label(px,py+1.25,str(j+1),3.6,'Bold','#ffffff',True)
    for j,t in enumerate(lines):
        label(x,109+j*7,t,2.95,'Bold' if j or i else 'Sans')
    label(x,131,'Pin 1  =  '+('3,3 V' if not i else 'GND'),4.6,'Bold',color)
line(15,139,195,139,muted)
label(15,150,'Przymiar 1:1   /   wydruk A4, skala 100%',4.8,'Bold')
label(15,158,'Wyłącz dopasowanie do strony. Zmierz odcinek kontrolny, zanim przyłożysz moduł.',3.2)
c.setLineWidth(.15)
for i,color in enumerate(groups):
    x,y = 35+i*94,179
    box(x,y,44.5,30)
    box(x+3,y+10,9,6,'#12705c','#c7ebe2')
    box(x+17.75,y+23.675,9,7.35)
    label(x+22.25,y+28.5,'USB',2.4,'Bold',ink,True)
    c.setDash(1,.7)
    if not i:
        box(x+.795,y+4.27,12.4,20.8,color)
    else:
        box(x+1.26,y-6.45,15.1,30,color)
    c.setDash()
    for col,points in groups.items():
        for u,v,d in points:
            c.setStrokeColor(col if col==color else '#b2bdc7')
            c.circle(x+u,297-y-v,d/2)
    label(x+25,y+9,'J5 BLUE' if i else 'J4 RED',3.45,'Bold',color,True)
    label(x+25,y+15,'8 × Ø '+('1,05' if i else '0,75'),2.7,'Sans',ink,True)
    label(x+22.25,218,'44,5 × 30 mm',3.1,'Sans',muted,True)
line(15,233,65,233)
for x in (15,65):
    line(x,231,x,235)
label(70,234,'50 mm   /   odcinek kontrolny',3.2,'Bold')
for i,t in enumerate([
    'Linia przerywana oznacza obrys radia. Zielony prostokąt oznacza podkładkę 9 × 6 mm.',
    'Sprawdź raster, przekątną pinów i ich oznaczenia. GDO0 oraz GDO2 pozostają wolne.',
    'Przed lutowaniem potwierdź masę miernikiem. Przy rozbieżności nie podłączaj zasilania.',
    'Przytnij piny pod PCB do 1 mm. Sprawdź luz nad C6 i C7 oraz pod pokrywą.',
    'Tylko do izolowanych prób. Firmware Studio rozpoczyna nadawanie po włączeniu.']):
    label(15,248+i*7,t,3.15,'Bold' if i==4 else 'Sans',ink)

c.showPage()
c.scale(mm,mm)
c.setLineWidth(.3)
green = '#12705c'
label(15,17,'TPMS   /   STUDIO B3.3                                     MONTAŻ RADIA',3.3,'Bold',muted)
label(15,31,'Jedna podkładka pod wybrane radio',7,'Bold')
label(15,41,'Przekrój poglądowy. Antena po lewej, fabryczna listwa z pinami po prawej.',3.5)
for is_red,y,tone,name,gap,z,film in [
        (True,92,red,'RED   /   J4','1,60','1,40','0,10'),
        (False,162,blue,'BLUE   /   J5','2,54','2,20','0,17')]:
    label(15,y-33,name,4.8,'Bold',tone)
    h = 12 if is_red else 19
    box(24,y,79,7,ink,'#d7e5ea')
    box(33 if is_red else 15,y-h-5,70 if is_red else 88,5,tone,
        '#fbdedc' if is_red else '#dbeaf8')
    box(89 if is_red else 81,y-h,6 if is_red else 14,h,ink,muted)
    for x in ([92] if is_red else [84,92]):
        box(x-.7,y-h-8,1.4,h+18,ink,'#edbb6a')
    box(46,y-h,23,h,ink,'#edbb6a')
    box(46,y-h+1.5,23,h-3,green,'#c7ebe2')
    label(57.5,y-h/2+1,'9 × 6',3,'Bold',green,True)
    label(57.5,y+5,'PCB B3.3',3,'Bold',ink,True)
    label(40,y-h-1.4,'moduł',2.8,'Bold',tone)
    for j,(key,value) in enumerate([('Szczelina przy listwie',gap),('Wydruk Z',z),('Klej na stronę',film)]):
        label(111,y-20+j*8,key,3.55)
        label(157,y-20+j*8,value+' mm',3.55,'Bold')
    label(111,y+4,name.split()[0]+'_spacer.stl',3.55,'Bold',tone)
    line(15,y+16,195,y+16,muted)
box(15,186,6,4,green,'#c7ebe2')
label(24,189.5,'drukowana podkładka',3.3)
box(80,186,6,4,ink,'#edbb6a')
label(89,189.5,'klej przy podkładce',3.3)
box(143,186,6,4,ink,muted)
label(152,189.5,'listwa pinów',3.3)
label(15,207,'Zmierz szczelinę przed wydrukiem',5,'Bold')
label(15,217,'Wysokość wydruku = szczelina między płytkami − grubość obu spoin.',3.7,'Bold',green)
for i,t in enumerate([
    'Wymiary powyżej to założenia. Przymierz moduł na fabrycznej listwie bez lutowania.',
    'Sprawdź, czy spód nad ramką SPACER jest płaski. Dopasuj tylko wymiar Z wydruku.',
    'Zostaw miejsce na klej zgodnie z jego instrukcją. Zmierz wydruk i przymierz na sucho.',
    'Przyklej podkładkę do obu płytek. Dłuższy bok biegnie równolegle do rzędu pinów.',
    'Ustal moduł równolegle do PCB do pełnego utwardzenia. Potem przylutuj osiem pinów.',
    'Pozostaw wolne otwory BLUE i pola NC w RED. Sprawdź luz sprężyny oraz pokrywy.']):
    label(15,230+i*8,t,3.35)
label(15,282,'Klej i tworzywo muszą być izolacyjne. Nie zalewaj pinów ani anteny.',3.5,'Bold')
c.save()
