"""Build schema-1 image catalog; no executable code is downloaded by the camera."""
import pathlib, hashlib, json, re, struct
root=pathlib.Path(__file__).resolve().parents[1]
formats={"frames":("frame-png",{".png"}),"places":("place-image",{".png",".jpg",".jpeg"}),"face-2d":("face-2d",{".png"}),"color":("lut",{".cube",".png"}),"face-3d":("face-3d",{".glb",".gltf"}),"animated":("animated",{".gif",".webp",".json"})}
filters=[]
def entries(folder):
    base=root/folder
    yield from sorted(base.glob("*"))
    if folder=="face-2d":
        for anchor in ("forehead","eyes","nose","mouth"):
            yield from sorted((base/anchor).glob("*"))
for folder,(kind,exts) in formats.items():
    for p in entries(folder):
        if not p.is_file() or p.suffix not in exts: continue
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,100}\.[a-z0-9]+",p.name) or ".." in p.name: raise ValueError(f"Unsafe filename: {p.name}")
        b=p.read_bytes()
        if not b or len(b)>8*1024*1024: raise ValueError(f"Invalid size: {p.name}")
        if p.suffix==".png":
            if len(b)<24 or b[:8]!=b"\x89PNG\r\n\x1a\n" or b[12:16]!=b"IHDR": raise ValueError(f"Invalid PNG: {p.name}")
            w,h=struct.unpack(">II",b[16:24])
            if not 1<=w<=4096 or not 1<=h<=4096: raise ValueError(f"Invalid dimensions: {p.name}")
        if p.suffix in {".jpg",".jpeg"} and not b.startswith(b"\xff\xd8\xff"): raise ValueError(f"Invalid JPEG: {p.name}")
        filters.append(dict(type=kind,path=p.relative_to(root).as_posix(),name=p.stem.replace("-"," ").replace("_"," ").title(),sha256=hashlib.sha256(b).hexdigest()))
if sum(f["type"] in {"frame-png","place-image","face-2d"} for f in filters)>100: raise ValueError("At most 100 supported remote images in V1.6")
# V1.7 data-only AR packs (schema 1 catalog is backward-compatible).
import math
def choice(o,k,default,items):
    value=o.get(k,default)
    if value not in items: raise ValueError(f"Unknown {k}: {value}")
    return value
def number(o,k,default,lo,hi):
    v=o.get(k,default)
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi: raise ValueError(f"Invalid {k}")
    return v
def ar_entry(p):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}",p.parent.name): raise ValueError(f"Invalid folder: {p.parent.name}")
    b=p.read_bytes()
    if len(b)>32768: raise ValueError("AR config too large")
    spec=json.loads(b)
    if spec.get("schema")!=1 or not isinstance(spec.get("name"),str) or not 1<=len(spec["name"].strip())<=60: raise ValueError("Invalid AR name/schema")
    icon=spec.get("icon","✨")
    if not isinstance(icon,str) or len(icon.encode("utf-16-le"))//2>12: raise ValueError("Icon too long")
    layers=spec.get("layers")
    if not isinstance(layers,list) or not 1<=len(layers)<=8: raise ValueError("1-8 layers required")
    assets={}
    for o in layers:
        kind=choice(o,"kind","image",["image","sparkles","blush","confetti","fireworks"])
        anchor=choice(o,"anchor","eyes",["forehead","eyes","nose","mouth","left-eye","right-eye","left-cheek","right-cheek","screen"])
        trigger=choice(o,"trigger","always",["always","smile","mouth-open","blink","wink-left","wink-right","group-smile"])
        choice(o,"animation","none",["none","pulse","float","spin","pop","burst"])
        if trigger=="group-smile" and anchor!="screen" or anchor=="screen" and trigger not in ("group-smile","always") or kind=="fireworks" and anchor!="screen": raise ValueError("Invalid anchor/trigger")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}",o.get("color","#FFD45A")): raise ValueError("Bad color")
        for k,default,lo,hi in [("width",1,.05,2 if anchor=="screen" else 6),("x",0,-4,4),("y",0,-4,4),("angle",0,-360,360),("threshold",.36,.05,.95),("opacity",1,0,1),("count",12,1,32),("duration",1400,200,5000)]: number(o,k,default,lo,hi)
        if "unmirror" in o and not isinstance(o["unmirror"],bool): raise ValueError("unmirror must be boolean")
        if kind=="image":
            file=o.get("file","")
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}\.png",file): raise ValueError("Invalid image name")
            img=(p.parent/file).read_bytes()
            if not 24<=len(img)<=8*1024*1024 or img[:8]!=b"\x89PNG\r\n\x1a\n" or img[12:16]!=b"IHDR": raise ValueError("Invalid PNG")
            w,h=struct.unpack(">II",img[16:24])
            if not 1<=w<=4096 or not 1<=h<=4096: raise ValueError("PNG dimensions")
            assets[file]=hashlib.sha256(img).hexdigest()
    if len(assets)>4: raise ValueError("Max 4 PNG assets")
    return dict(type="ar-2d",path=p.relative_to(root).as_posix(),name=spec["name"],sha256=hashlib.sha256(b).hexdigest(),spec=spec,assets=assets)
# Do not replace the last good catalog if a new pack is invalid.
for p in sorted((root/"filters").glob("*/filter.json")):
    filters.append(ar_entry(p))
if len([f for f in filters if f["type"] in {"frame-png","place-image","face-2d","ar-2d"}])>100: raise ValueError("Max 100 supported remote entries")
result=json.dumps({"schema":1,"filters":filters},ensure_ascii=False,indent=2)+"\n"
if len(result.encode())>512*1024: raise ValueError("Catalog too large")
(root/"catalog.json").write_text(result,encoding="utf-8")
