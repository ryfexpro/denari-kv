import json, math, io, time, requests
from PIL import Image, ImageDraw, ImageFont
UA={"User-Agent":"denari-kv-apartments-map/1.0 (contact: info@kevot.ai)"}
B=json.load(open("coords.json"))
def px(lat,lon,z):
    n=2**z; x=(lon+180)/360*n; y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    return x*256,y*256
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
cache={}
def tile(z,x,y):
    k=(z,x,y)
    if k not in cache:
        r=requests.get(f"https://tile.openstreetmap.org/{z}/{x}/{y}.png",headers=UA,timeout=30); time.sleep(0.15)
        cache[k]=Image.open(io.BytesIO(r.content)).convert("RGB")
    return cache[k]
def render(pts,W,H,z,fname,R=30,fs=30,extra=None):
    xs=[px(p["lat"],p["lon"],z) for p in pts]
    cx=(min(x for x,_ in xs)+max(x for x,_ in xs))/2; cy=(min(y for _,y in xs)+max(y for _,y in xs))/2
    left=cx-W/2; top=cy-H/2
    img=Image.new("RGB",(W,H),"white")
    for tx in range(int(left//256),int((left+W)//256)+1):
        for ty in range(int(top//256),int((top+H)//256)+1):
            img.paste(tile(z,tx,ty),(int(tx*256-left),int(ty*256-top)))
    d=ImageDraw.Draw(img); f=ImageFont.truetype(FB,int(R*1.15)); fl=ImageFont.truetype(FB,fs)
    marks=[(x-left,y-top,p) for (x,y),p in zip(xs,pts)]
    boxes=[(x-R,y-R,x+R,y+R) for x,y,_ in marks]
    def hit(b):
        return any(not(b[2]<o[0] or b[0]>o[2] or b[3]<o[1] or b[1]>o[3]) for o in boxes) or b[0]<0 or b[1]<0 or b[2]>W or b[3]>H
    lines=[]; labels=[]
    for x,y,p in marks:
        lab=p["label"]; tw=d.textlength(lab,font=fl); th=fs+14
        best=None
        for dist in (R+14,R+70,R+130,R+200):
            for ax,ay in ((1,0),(-1,0),(0,-1),(0,1),(1,-1),(1,1),(-1,-1),(-1,1)):
                bx=x+ax*dist-(tw+16 if ax<0 else (tw+16)/2 if ax==0 else 0)
                by=y+ay*dist-(th if ay<0 else th/2 if ay==0 else 0)
                b=(bx,by,bx+tw+16,by+th)
                if not hit(b): best=b; break
            if best: break
        if not best: best=(x+R+10,y-th/2,x+R+10+tw+16,y+th/2)
        boxes.append(best); labels.append((best,lab,x,y))
    for b,lab,x,y in labels:
        lx=min(max(x,b[0]),b[2]); ly=min(max(y,b[1]),b[3])
        d.line([x,y,lx,ly],fill=(214,40,40),width=4)
    for b,lab,x,y in labels:
        d.rounded_rectangle(b,radius=8,fill="white",outline=(214,40,40),width=3)
        d.text((b[0]+8,b[1]+6),lab,font=fl,fill=(20,20,20))
    for x,y,p in marks:
        d.ellipse([x-R,y-R,x+R,y+R],fill=(214,40,40),outline="white",width=5)
        s=str(p["n"]); w=d.textlength(s,font=f); d.text((x-w/2,y-R*0.72),s,font=f,fill="white")
    fsm=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",18)
    t="© OpenStreetMap contributors"; tw=d.textlength(t,font=fsm)
    d.rectangle([W-tw-14,H-28,W,H],fill="white"); d.text((W-tw-7,H-25),t,font=fsm,fill=(80,80,80))
    img.save(fname)
cl=[b for b in B if b["n"]<=7]
lat=sum(b["lat"] for b in cl)/7; lon=sum(b["lon"] for b in cl)/7
over=[{"n":"1–7","label":"Центр: Пушкина / Ал. чел Бун (см. схему 2)","lat":lat,"lon":lon}]+[b for b in B if b["n"]>7]
render(over,2400,1700,16,"overview.png",R=38,fs=32)
render(cl,2400,1300,18,"detail.png",R=30,fs=30)
print("ok")
