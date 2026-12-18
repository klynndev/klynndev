"""Original looping cartoon. Optional: regenerate locally with Pillow installed.
Run: python scripts/make_coding_gif.py
"""
from math import sin, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, S = 360, 260, 2
OUT = Path(__file__).resolve().parents[1] / "assets" / "coding.gif"
FRAMES = 48

def draw_frame(t):
    im = Image.new("RGB", (W*S, H*S), "#181524")
    d = ImageDraw.Draw(im)
    def rect(b, fill, edge=None, w=1, r=0):
        b = tuple(round(v*S) for v in b)
        if r:
            d.rounded_rectangle(b, radius=round(r*S), fill=fill, outline=edge, width=max(1,round(w*S)))
        else:
            d.rectangle(b, fill=fill, outline=edge, width=max(1,round(w*S)))
    def ellipse(b, fill, edge=None, w=1):
        d.ellipse(tuple(round(v*S) for v in b), fill=fill, outline=edge, width=max(1,round(w*S)))
    def line(pts, fill, w=2):
        d.line([(round(x*S),round(y*S)) for x,y in pts], fill=fill, width=round(w*S), joint="curve")
    def poly(pts, fill, edge=None, w=1):
        p=[(round(x*S),round(y*S)) for x,y in pts]
        d.polygon(p,fill=fill)
        if edge: d.line(p+[p[0]],fill=edge,width=max(1,round(w*S)),joint="curve")
    # Gradient-like concentric shapes, sparse stars, and coding window.
    rect((1,1,359,259),"#161320","#594576",1,15)
    ellipse((49,21,316,255),"#201932")
    ellipse((79,37,292,249),"#271d3f")
    ellipse((99,59,271,234),"#30234a")
    for x,y in [(21,57),(335,74),(34,125),(313,136),(261,23),(77,30)]:
        ellipse((x,y,x+2,y+2),"#79639b")
    rect((20,21,119,88),"#100f1c","#634b8d",1,7)
    line([(20,36),(119,36)],"#48365c",1)
    for i,c in enumerate(["#f094bc","#d1b0ff","#86d9cf"]): ellipse((28+i*7,27,32+i*7,31),c)
    lengths=[29,43,23,35,17]
    for i,n in enumerate(lengths):
        y=45+i*8
        line([(31+(i%2)*7,y),(31+(i%2)*7+n,y)],["#cab0fa","#7ccbe9","#8098b8"][i%3],2)
    if (t//5)%2==0: rect((77,76,80,80),"#c9afff")
    # Floating decorative brackets.
    line([(301,43),(292,51),(301,59)],"#b69aff",3)
    line([(322,43),(331,51),(322,59)],"#b69aff",3)
    line([(315,40),(308,62)],"#8cd4f8",2)
    # Desk and shadow.
    ellipse((64,217,304,244),"#0f0e18")
    rect((19,222,341,237),"#4d3766","#100e19",2,5)
    line([(28,223),(331,223)],"#9677bb",2)
    # Hoodie torso.
    rect((115,137,249,224),"#6d4a9f","#110d1d",3,37)
    ellipse((123,140,242,216),"#7852ac")
    poly([(146,145),(182,170),(215,145),(204,179),(182,191),(159,178)],"#36284f","#1c152c",2)
    rect((171,130,195,155),"#d69a7b","#221925",2,8)
    line([(168,183),(168,206)],"#d3b6fc",2)
    line([(198,183),(198,206)],"#d3b6fc",2)
    bob=sin(2*pi*t/FRAMES)*1.4
    # Oversized cartoon head with dark hair.
    ellipse((119,70+bob,144,104+bob),"#e0a888","#221824",2)
    ellipse((222,70+bob,246,104+bob),"#e0a888","#221824",2)
    rect((131,47+bob,234,139+bob),"#f2c19e","#221824",3,36)
    poly([(128,84+bob),(128,57+bob),(141,39+bob),(163,29+bob),(194,29+bob),(220,40+bob),(237,58+bob),(238,87+bob),(225,91+bob),(221,66+bob),(205,58+bob),(183,68+bob),(159,57+bob),(144,67+bob),(141,88+bob)],"#191820","#100e16",2)
    line([(148,47+bob),(165,39+bob),(187,37+bob),(206,45+bob)],"#393541",3)
    # Glasses and expression.
    for x in [142,188]:
        rect((x,84+bob,x+37,108+bob),"#f4c6a7","#24202d",3,7)
        line([(x+5,89+bob),(x+18,89+bob)],"#ffe2cb",2)
    line([(179,93+bob),(188,93+bob)],"#24202d",3)
    line([(131,89+bob),(142,95+bob)],"#24202d",2)
    line([(225,95+bob),(235,89+bob)],"#24202d",2)
    blink = t in (22,23,24,45)
    for x in [160,205]:
        if blink: line([(x-5,97+bob),(x+5,97+bob)],"#34252b",2)
        else:
            ellipse((x-3,91+bob,x+3,99+bob),"#34252b")
            ellipse((x-1,92+bob,x+1,94+bob),"#fff4e6")
    ellipse((145,110+bob,158,114+bob),"#e8a18e")
    ellipse((208,110+bob,221,114+bob),"#e8a18e")
    line([(178,119+bob),(184,121+bob),(190,118+bob)],"#86564e",2)
    # Typing arms and hands, alternating downward strokes.
    for side in [-1,1]:
        x=182+side*58
        hand_x=182+side*33
        down=2.4*sin(2*pi*t/8 + (pi if side==1 else 0))
        line([(x,172),(x+side*7,190),(hand_x,208+down)],"#21172f",24)
        line([(x,172),(x+side*7,190),(hand_x,208+down)],"#8960bd",19)
        ellipse((hand_x-11,199+down,hand_x+11,215+down),"#efbb99","#322137",2)
        for k in range(3): line([(hand_x-6+k*4,209+down),(hand_x-6+k*4,213+down)],"#b87e69",1)
    # Laptop, keyboard and pulsing code logo.
    rect((115,217,263,224),"#c5bee1","#21172e",2,4)
    poly([(117,161),(252,161),(263,218),(125,218)],"#bab1d6","#21172e",3)
    poly([(121,164),(249,164),(259,215),(128,215)],"#d4cae7")
    glow = "#8b65d3" if t%12<6 else "#6e4cae"
    ellipse((176,177,207,208),"#a99ac9")
    line([(182,186),(177,192),(182,198)],glow,2)
    line([(200,186),(205,192),(200,198)],glow,2)
    line([(195,183),(188,201)],glow,2)
    rect((236,203,249,213),"#9e88cb",None,1,2)
    # Mug and drifting steam.
    rect((45,191,75,221),"#a88ad8","#21182d",2,5)
    ellipse((68,194,84,211),None,"#a88ad8",4)
    ellipse((48,189,72,195),"#473258","#21182d",1)
    for j in range(2):
        pts=[]
        for k in range(10):
            yy=184-k*2
            xx=56+j*8+2.5*sin(k*.45+2*pi*t/FRAMES+j)
            pts.append((xx,yy))
        line(pts,"#b6a1d6",1)
    # Tiny status LED.
    ellipse((300,225,305,230),"#7be4bd" if t%16<12 else "#40635f")
    return im.resize((W,H),Image.Resampling.LANCZOS)

frames=[draw_frame(t) for t in range(FRAMES)]
palette=frames[0].convert("P",palette=Image.Palette.ADAPTIVE,colors=192)
frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
OUT.parent.mkdir(exist_ok=True)
frames[0].save(OUT, save_all=True, append_images=frames[1:], loop=0, duration=85, optimize=True, disposal=1)
