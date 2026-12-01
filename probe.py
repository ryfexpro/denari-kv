import requests,time,json
UA={"User-Agent":"denari-kv-map/1.0 (contact: info@kevot.ai)"}
qs=[{"street":"98/1 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"98 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"96 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"100 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"90 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"110 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"},{"street":"80 Strada Bogdan Petriceicu Hașdeu","city":"Chișinău"}]
out=[]
for q in qs:
    q.update(format="json",limit=1,countrycodes="md")
    r=requests.get("https://nominatim.openstreetmap.org/search",params=q,headers=UA,timeout=30).json(); time.sleep(1.2)
    out.append([q["street"], r[0]["lat"] if r else None, r[0]["lon"] if r else None, r[0]["display_name"][:70] if r else None])
json.dump(out,open("probe.json","w"),ensure_ascii=False,indent=1)
