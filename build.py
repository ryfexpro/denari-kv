import json, math, io, time, requests
from PIL import Image, ImageDraw, ImageFont
UA={"User-Agent":"denari-kv-map/1.0 (contact: info@kevot.ai)"}
B=json.load(open("buildings.json"))
out=[]
for b in B:
    r=None
    if b.get("fix"):
        b["lat"],b["lon"]=b["fix"]; b["found"]="manual (Google Maps)"; out.append(b); continue
    for q in b["q"]:
        res=requests.get("https://nominatim.openstreetmap.org/search",params={"q":q,"format":"json","limit":1,"countrycodes":"md"},headers=UA,timeout=30).json()
        time.sleep(1.2)
        if res: r=res[0]; break
    b["lat"]=float(r["lat"]) if r else None; b["lon"]=float(r["lon"]) if r else None
    b["found"]=r["display_name"] if r else None
    out.append(b)
json.dump(out,open("coords.json","w"),ensure_ascii=False,indent=1)
pts=[b for b in out if b["lat"]]
def px(lat,lon,z):
    n=2**z; x=(lon+180)/360*n; y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    return x*256,y*256
W,H=2400,1500; pad=180
for z in range(18,12,-1):
    xs=[px(b["lat"],b["lon"],z) for b in pts]
    minx=min(x for x,_ in xs);maxx=max(x for x,_ in xs);miny=min(y for _,y in xs);maxy=max(y for _,y in xs)
    if (maxx-minx)*2<=W-2*pad and (maxy-miny)*2<=H-2*pad: break
cx=(minx+maxx)/2; cy=(miny+maxy)/2
# tiles @2x: 512px per tile at zoom z => scale factor 2 relative to 256 world px
S=2; left=cx*S-W/2; top=cy*S-H/2
img=Image.new("RGB",(W,H),"white")
t0x=int(left//512); t0y=int(top//512); t1x=int((left+W)//512); t1y=int((top+H)//512)
for tx in range(t0x,t1x+1):
    for ty in range(t0y,t1y+1):
        u=f"https://a.basemaps.cartocdn.com/rastertiles/voyager/{z}/{tx}/{ty}@2x.png"
        t=Image.open(io.BytesIO(requests.get(u,headers=UA,timeout=30).content)).convert("RGB")
        img.paste(t,(int(tx*512-left),int(ty*512-top)))
d=ImageDraw.Draw(img)
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",40)
fl=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
for b in pts:
    x,y=px(b["lat"],b["lon"],z); x=x*S-left; y=y*S-top
    R=34
    d.ellipse([x-R,y-R,x+R,y+R],fill=(214,40,40),outline="white",width=5)
    s=str(b["n"]); w=d.textlength(s,font=f); d.text((x-w/2,y-24),s,font=f,fill="white")
    lab=b["label"]; tw=d.textlength(lab,font=fl)
    lx=x+R+10; ly=y-20
    d.rounded_rectangle([lx-8,ly-6,lx+tw+8,ly+40],radius=8,fill="white",outline=(214,40,40),width=3)
    d.text((lx,ly),lab,font=fl,fill=(20,20,20))
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",20)
d.text((W-420,H-34),"© OpenStreetMap contributors © CARTO",font=fs,fill=(90,90,90))
img.save("map.png")
print("zoom",z)
