"""Render a verified preview with ReportLab and DejaVu Sans."""
from sys import argv
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from camaro_round import load, verify, MODELS

doc = load(argv[1])
verify(doc)
for font,suffix in [('R',''),('B','-Bold')]:
    fm.registerFont(TTFont(font,'DejaVuSans'+suffix+'.ttf'))
pdf = Canvas(argv[2],pagesize=(595,842))
ink,teal,muted,red = '#152C42','#006A61','#476075','#A74223'
races = doc['races']
card = doc['card']


def txt(x,y,s,size=10,color=ink,font='R',width=510):
    s = str(s)
    size = min(size,size*width/max(1,fm.stringWidth(s,font,size)))
    pdf.setFont(font,size)
    pdf.setFillColor(color)
    pdf.drawString(x,842-y,s)


def band(y,h,color='#EDF4F5'):
    pdf.setFillColor(color)
    pdf.rect(34,842-y-h,527,h,fill=1,stroke=0)


def page(title,sub):
    txt(36,40,'CAMARO    /    V75     •     '+card['track']+'     /     '+card['date'],10,teal,'B')
    txt(462,40,'PRELIMINÄR',10,red,'B')
    txt(36,85,title,24,ink,'B')
    txt(36,110,sub,10,muted)
    band(792,2)
    txt(36,813,'Historik t.o.m. '+doc['history_through']+'    /    Låst '+doc['locked_at'][:16].replace('T',' ')+' UTC',9,muted)
    txt(510,813,str(pdf.getPageNumber())+' / 9',9,teal,'B')


def line(y,xs,values,header=False,focus=False):
    for x,end,val in zip(xs,xs[1:]+[563],values):
        txt(x,y,val,9 if header else 10,teal if header or focus else ink,
            'B' if header or focus else 'R',end-x-4)


def score(p):
    return f'{100*p:.1f}'.replace('.',',')


page('Vem rankas först?','Sorterat inom varje avdelning efter 6M. O och C visar startnumret på respektive modells etta.')
xs = [42,80,252,297,333,369,420,467]
line(152,xs,['Avd','6M • nr och namn','6M','O','C','Gap','Gal.','Loppbild'],True)
for i,r in enumerate(races):
    e = r['field'][0]
    y = 185+36*i
    if i%2==0:
        band(y-20,32)
    line(y,xs,[i+1,str(e['number'])+' '+e['name'],score(e['6M']),
         *['/'.join(map(str,r['leaders'][m])) for m in MODELS[:2]],score(r['gap']),
         score(e['risk']),'Jämnt' if r['gap']<.03 else 'Öppet' if r['gap']<.10 else 'Tydlig etta'])
txt(36,453,'Så läser du rankningen',16,ink,'B')
for i,s in enumerate([
    'O är frysta Original. C är Converted med omräknade tider. 6M har även en individuell fartprofil.',
    'Modellpoängen summerar till 100 per lopp. De är inga verifierade vinstprocent.',
    'Gap är avståndet till tvåan i 6M. Under 3 poäng kallas jämnt och från 10 tydlig etta.',
    'Gal. är separat skattad galopprisk på skalan 0–100. Den ger inget extra avdrag.',
    'Loppbilden beskriver bara poängskillnaden. Modellerna delar historik och är beroende av varandra.',
    'Sidorna 2–8 visar hästarna. På sista sidan följer spikval och alternativa testsystem.']):
    txt(36,484+i*22,s)
band(631,130)
txt(45,655,'Kontroll före start',13,red,'B')
for i,s in enumerate(['Kontrollera strykningar, spår, distanser och kuskbyten mot aktuell officiell lista.',
    'En ändring kräver en ny version. Den här förhandsbilden sparas separat.',
    'Namnmatchning utan häst-ID kan missa historik. Noll starter betyder ingen träff i arkivet.',
    'Ingen streckprocent eller marknadsinformation ingår i poängen.']):
    txt(45,680+20*i,s,10,ink,'R',503)
pdf.showPage()
for i,r in enumerate(races,1):
    f = r['field']
    base = min(e['distance'] for e in f)
    page(f"V75-{i}    /    {r['method']}    /    {base} m",
         f"Lopp {r['race']}    •    {len(f)} hästar    •    Gap till tvåan {score(r['gap'])} poäng    •    Sortering efter 6M")
    xs=[40,62,220,281,320,358,398,431,473,516]
    line(149,xs,['Nr','Häst','Spår + m','O','C','6M','Hist.','D / T','Rep.','Gal.'],True)
    for j,e in enumerate(f):
        y = 175+25*j
        if j%2==0:
            band(y-16,24)
        line(y,xs,[e['number'],e['name'],f"{e['spot']} +{e['distance']-base}",
            *[score(e[m]) for m in MODELS],e['starts'],f"{e['direct']} / {e['converted']}",
            '–' if e['repeat'] is None else str(round(e['repeat']*100))+'%',score(e['risk'])],focus=j==0)
    txt(36,568,'Vad skiljer ettan från tvåan?',15,ink,'B')
    v = list(r['delta'].values())
    groups = {'Tidigare resultat':v[:3]+v[43:47],'Fart':v[3:7]+v[36:40]+v[51:54],
              'Galopphistorik':v[7:9],'Spår och tillägg':v[9:26],'Form':v[26:36],
              'Motstånd och Elo':v[40:43],'Kusk och tränare':v[47:51],'Fartprofil':v[54:]}
    for j,(k,a) in enumerate(sorted(groups.items(),key=lambda x:-abs(sum(x[1])))[:4]):
        x,y = 36+260*(j%2),599+25*(j//2)
        txt(x,y,k,11)
        txt(x+170,y,f'{sum(a):+.3f}'.replace('.',','),11,teal if sum(a)>=0 else red,'B')
    txt(36,651,'De fyra största bidragen på modellens logaritmiska skala. Plus gynnar ettan och minus tvåan.',9,muted)
    band(677,98)
    for j,s in enumerate(['Hist. visar aktiva starter i arkivet. Spår anges tillsammans med tillägg i meter.',
        'D / T visar direkt jämförbara tider och totalt antal inklusive omräknade tider under 120 dagar.',
        'Rep. visar andelen inom 0,5 s/km från bästa jämförbara tid. Streck betyder för få tider.',
        'Gal. är en osäker skattning, särskilt vid få starter. Poäng avrundas först efter rankning.']):
        txt(44,698+20*j,s,9,muted)
    pdf.showPage()
page('Spikval och testsystem','Enbart 6M styr dessa fyra alternativ. Varje kolumn är ett separat försök med samma budgettak.')
txt(36,151,'Spikordning',15,ink,'B')
for j,i in enumerate(doc['candidates'][:3]):
    e = races[i-1]['field'][0]
    txt(36,180+j*25,f"{j+1}.   V75-{i}     {e['number']}  {e['name']}",11,teal,'B',335)
    txt(382,180+j*25,'6M   '+score(e['6M'])+'     Gal.   '+score(e['risk']))
txt(36,263,'Endast ensamma rankettor kan bli spikar. De sorteras på oavrundad modellpoäng.',10,muted)
xs=[42,93,207,323,438]
systems=doc['systems']
line(313,xs,['Avd','A • 1 spik','B • 2 spikar','C • 3 spikar','D • 1 + lås'],True)
for i in range(7):
    y=348+i*36
    if not i%2:
        band(y-20,32)
    line(y,xs,[i+1]+[', '.join(map(str,systems[k]['picks'][i])) if k in systems else '–' for k in 'ABCD'])
line(610,xs,['Rader']+[systems[k]['rows'] if k in systems else '–' for k in 'ABCD'],True)
line(636,xs,['Pris']+[f"{systems[k]['ore']/100:.2f} kr".replace('.',',') if k in systems else '–' for k in 'ABCD'],True)
txt(36,683,f"Tak {doc['budget']} kr per alternativ vid 60 öre per rad. D låser andra spikkandidaten med loppets tvåa.")
for k,s in systems.items():
    for other in systems:
        if other<k and s==systems[other]:
            txt(36,710,f'{other} och {k} täcker exakt samma rader och räknas som ett enda alternativ.',10,red,'B')
txt(36,754,'Forskningsunderlag. Inga spel är inlämnade.',10,muted)
pdf.save()
