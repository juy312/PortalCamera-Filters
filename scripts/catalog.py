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
(root/"catalog.json").write_text(json.dumps({"schema":1,"filters":filters},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
