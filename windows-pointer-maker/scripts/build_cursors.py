#!/usr/bin/env python3
"""Build Windows CUR/ANI and an offline visual test page from RGBA PNGs."""
import argparse
import base64
import io
import json
import math
from pathlib import Path
import struct
import zipfile
from PIL import Image, ImageDraw, ImageFont

DEFAULT_SIZES = [32, 48, 64, 96, 128, 192, 256]

ROLES = {
    "normal": ("通常選択", "default"), "text": ("テキスト選択", "text"),
    "link": ("リンク選択", "pointer"), "busy": ("ビジーです", "wait"),
    "size-ns": ("縦サイズ変更", "ns-resize"), "size-we": ("横サイズ変更", "ew-resize"),
    "size-nwse": ("斜めサイズ変更 1", "nwse-resize"), "size-nesw": ("斜めサイズ変更 2", "nesw-resize"),
    "move": ("移動", "move"),
    "unavailable": ("使用できません", "not-allowed"),
    "working": ("バックグラウンドで作業中", "progress"),
    "precision": ("精度選択", "crosshair"),
}

def valid_int(x):
    return isinstance(x, int) and not isinstance(x, bool)

def load_png(path):
    with Image.open(path) as src:
        if src.format != "PNG":
            raise ValueError(f"PNG required: {path}")
        if src.width != src.height:
            raise ValueError(f"square PNG required: {path}")
        if not ("A" in src.getbands() or "transparency" in src.info):
            raise ValueError(f"transparent PNG required: {path}")
        im = src.convert("RGBA")
    lo, hi = im.getchannel("A").getextrema()
    if lo == 255 or hi == 0:
        raise ValueError(f"PNG needs transparent and visible pixels: {path}")
    return im

def scale_hotspot(hot, n, size):
    return tuple(max(0, min(size-1, math.floor((v + 0.5)*size/n))) for v in hot)

def make_dib(image):
    w,h = image.size
    pix = image.load()
    stride = ((w + 31)//32)*4
    xor, mask = bytearray(), bytearray()
    for y in reversed(range(h)):
        row = bytearray(stride)
        for x in range(w):
            r,g,b,a = pix[x,y]
            if not a:
                r=g=b=0
                row[x//8] |= 1 << (7-x%8)
            xor.extend((b,g,r,a))
        mask.extend(row)
    head = struct.pack("<IiiHHIIiiII",40,w,2*h,1,32,0,len(xor)+len(mask),0,0,0,0)
    return head + xor + mask

def make_cur(images):
    # (size, scaled hotspot, exact RGBA image)
    offset = 6 + 16*len(images)
    entries, data = [], []
    for s,(x,y),im in images:
        dib = make_dib(im)
        entries.append(struct.pack("<BBBBHHII",s%256,s%256,0,0,x,y,len(dib),offset))
        data.append(dib)
        offset += len(dib)
    return struct.pack("<HHH",0,2,len(images)) + b"".join(entries+data)

def verify_cur(data):
    reserved,kind,count = struct.unpack_from("<HHH",data)
    if reserved != 0 or kind != 2 or not count:
        raise ValueError("bad CUR directory")
    result, offset = [], 6 + 16*count
    for i in range(count):
        w,h,col,res,x,y,n,off = struct.unpack_from("<BBBBHHII",data,6+i*16)
        w,h = w or 256,h or 256
        if off != offset or off+n > len(data) or col or res or not (x<w and y<h):
            raise ValueError("invalid CUR image location or hotspot")
        hdr,dw,dh,planes,bpp,compression = struct.unpack_from("<IiiHHI",data,off)
        expected = 40 + 4*w*h + ((w+31)//32)*4*h
        if (hdr,dw,dh,planes,bpp,compression)!=(40,w,2*h,1,32,0) or n != expected:
            raise ValueError("invalid cursor DIB")
        result.append([w,x,y])
        offset += n
    if offset != len(data):
        raise ValueError("extra cursor data")
    return result

def chunk(tag, data):
    return tag+struct.pack("<I",len(data))+data+(b"\0" if len(data)%2 else b"")

def make_ani(curs, ticks):
    count=len(curs)
    anih=struct.pack("<9I",36,count,count,0,0,0,0,ticks[0],1)
    payload=b"ACON"+chunk(b"anih",anih)+chunk(b"rate",struct.pack(f"<{count}I",*ticks))
    payload+=chunk(b"LIST",b"fram"+b"".join(chunk(b"icon",c) for c in curs))
    return chunk(b"RIFF",payload)

def chunks(data, start, end):
    while start < end:
        if start+8 > end: raise ValueError("truncated RIFF header")
        tag,n=struct.unpack_from("<4sI",data,start)
        p=start+8
        if p+n+(n%2)>end: raise ValueError("truncated RIFF chunk")
        yield tag,data[p:p+n]
        start=p+n+(n%2)

def verify_ani(data):
    if data[:4]!=b"RIFF" or data[8:12]!=b"ACON" or struct.unpack_from("<I",data,4)[0]!=len(data)-8:
        raise ValueError("invalid ACON")
    seq=list(chunks(data,12,len(data)))
    if [x[0] for x in seq]!=[b"anih",b"rate",b"LIST"]:
        raise ValueError("wrong ANI chunk order")
    header=struct.unpack("<9I",seq[0][1])
    cb,frames,steps,_,_,_,_,rate,flags=header
    if cb!=36 or frames!=steps or flags!=1 or rate==0:
        raise ValueError("invalid ANI header")
    rates=struct.unpack(f"<{steps}I",seq[1][1])
    if not all(rates): raise ValueError("invalid ANI rates")
    content=seq[2][1]
    if content[:4]!=b"fram": raise ValueError("missing fram")
    icons=list(chunks(content,4,len(content)))
    if len(icons)!=frames or any(t!=b"icon" for t,_ in icons): raise ValueError("invalid icon frames")
    meta=[verify_cur(c) for _,c in icons]
    if any(x!=meta[0] for x in meta): raise ValueError("inconsistent frame hotspots")
    return meta[0],list(rates)

def data_uri(im):
    f=io.BytesIO()
    im.save(f,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(f.getvalue()).decode("ascii")

def render_preview(previews):
    template=(Path(__file__).resolve().parents[1]/"assets"/"preview.html").read_text(encoding="utf-8")
    payload=json.dumps({"roles":ROLES,"cursors":previews},ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    return template.replace("/* CURSOR_DATA */",payload,1)

def size_comparison(comparison):
    """Actual-resolution first frames on light and dark backgrounds."""
    sizes=sorted({size for images in comparison.values() for size in images})
    groups=[sizes[i:i+7] for i in range(0,len(sizes),7)]
    widths=[124+sum(2*size+24 for size in g) for g in groups]
    heights=[40+len(comparison)*(max(g)+16) for g in groups]
    sheet=Image.new("RGB",(max(widths),sum(heights)),"#e4e7e2")
    draw=ImageDraw.Draw(sheet)
    try: font=ImageFont.load_default(size=14)
    except TypeError: font=ImageFont.load_default()
    top=0
    for group,group_h in zip(groups,heights):
        row_h=max(group)+16; x=124
        for size in group:
            draw.text((x+4,top+10),f"{size}px",fill="#18231f",font=font);x+=2*size+24
        for row,(role,images) in enumerate(comparison.items()):
            y=top+40+row*row_h;draw.text((8,y+5),role,fill="#18231f",font=font);x=124
            for size in group:
                for k,color in enumerate( ("#ffffff", "#242a2c") ):
                    left=x+k*(size+4);draw.rectangle((left,y,left+size-1,y+size-1),fill=color)
                    im=images.get(size)
                    if im is not None:sheet.paste(im,(left,y),im)
                x+=2*size+24
        top+=group_h
    return sheet

def package_output(outdir, outputs, result, sources, comparison, html, windows_ani):
    sheet=size_comparison(comparison); png=io.BytesIO();sheet.save(png,format="PNG")
    (outdir/"size-preview.png").write_bytes(png.getvalue())
    readme="""ポインター実験室 / Windowsでポインターを使う方法

■ まず試してみる
1. ZIPを解凍します。
2. preview.htmlを開きます。作ったポインターは最初から読み込まれています。
3. 好きなサイズに切り替えて試せます。

■ Windowsで使うファイルはどれ？
・静止画（.cur）：一括読み込み用 フォルダのファイルを選びます。
・アニメーション（.ani）：Windows設定用_ANI フォルダを開き、使いたいサイズのフォルダからファイルを1つ選びます。
  例：64pxのビジーポインターなら「Windows設定用_ANI/64/ビジーです.ani」。
  7サイズのうち、ポインター1種類につき1ファイルだけ設定すればOKです。

「一括読み込み用」のANIは実験室でサイズを切り替えて試すためのものです。
Windowsでは読み込めないことがあるため、Windows設定用_ANIのファイルを使ってください。

■ Windowsの設定を変更する
1. 設定 → アクセシビリティ → マウス ポインターとタッチ を開きます。
2. 「ポインター画像をカスタマイズする」を開きます。
3. 変えたいポインターの「参照」を押し、同じ名前のファイルを選びます。
   例：通常選択なら「通常選択.cur」です。

「ポインター画像をカスタマイズする」が見つからない場合：
設定 → Bluetoothとデバイス → マウス → マウスの追加設定
→「ポインター」タブ → 変えたいポインターを選ぶ →「参照」→「適用」または「OK」。

■ 元に戻す
Windowsの設定で「リセット」するか、既定のポインターの組み合わせを選びます。
設定したファイルは移動・削除しないでください。
ポインター全体の大きさはWindowsの「マウス ポインターとタッチ」の「サイズ」で調整できます。

Windowsでの実際の動作は、設定後に確認してください。

■ 今回作ったポインター
"""+ "\n".join(m["file"] for m in result.values())+"\n\n資料：サイズ比較・変換情報／素材：元の画像\n"
    destination=outdir/"cursor-pack.zip"
    with zipfile.ZipFile(destination,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,blob in outputs.items():z.writestr("一括読み込み用/"+name,blob)
        for name, blob in windows_ani.items():z.writestr("Windows設定用_ANI/"+name,blob)
        z.writestr("preview.html",html)
        z.writestr("README.txt",readme.encode("utf-8-sig"))
        z.writestr("資料/result.json",json.dumps(result,ensure_ascii=False,indent=2))
        z.writestr("資料/size-preview.png",png.getvalue())
        for role,paths in sources.items():
            for i,path in enumerate(paths,1):z.write(path,f"素材/{role}/{role}-{i:03d}.png")
    with zipfile.ZipFile(destination) as z:
        assert z.testzip() is None
        assert {n.split("/",1)[1] for n in z.namelist() if n.startswith("一括読み込み用/")}==set(outputs)
    return destination

def build(manifest, outdir):
    spec=json.loads(manifest.read_text(encoding="utf-8"))
    items=spec.get("cursors")
    if not isinstance(items,list) or not items:
        raise ValueError("cursors must be a nonempty list")
    seen=set()
    outputs, previews, result, sources, comparison = {}, {}, {}, {}, {}
    windows_ani = {}
    for item in items:
        role=item["role"]; mode=item["mode"]
        if role not in ROLES or role in seen: raise ValueError(f"invalid or duplicate role {role}")
        seen.add(role)
        if mode not in ("static","animated"): raise ValueError("invalid mode")
        paths=item["frames"]
        if not isinstance(paths,list) or not paths or not all(isinstance(p,str) for p in paths):
            raise ValueError("frames must be a nonempty list of PNG paths")
        if (mode=="static" and len(paths)!=1) or (mode=="animated" and not 2<=len(paths)<=120):
            raise ValueError("static: 1 frame; animated: 2–120 frames")
        frames=[load_png(manifest.parent/p) for p in paths]
        n=frames[0].width
        if any(f.size!=(n,n) for f in frames): raise ValueError("inconsistent source frame dimensions")
        hs=item["hotspot"]
        if not isinstance(hs,list) or len(hs)!=2 or any(not valid_int(v) or not 0<=v<n for v in hs):
            raise ValueError("hotspot must be valid source-pixel coordinates")
        sizes=item.get("sizes", DEFAULT_SIZES)
        if not isinstance(sizes,list) or not sizes or any(not valid_int(s) or not 16<=s<=256 for s in sizes):
            raise ValueError("sizes must be integer pixels in 16..256")
        sizes=sorted(set(sizes))
        durations=item.get("durations_ms",[150]*len(frames))
        if not isinstance(durations,list) or len(durations)!=len(frames) or any(isinstance(d,bool) or not isinstance(d,(int,float)) or not math.isfinite(d) or not 1<=d<=60000 for d in durations):
            raise ValueError("durations_ms must match frame count, 1..60000")
        ticks=[max(1,round(d*60/1000)) for d in durations]
        hot={str(s):scale_hotspot(hs,n,s) for s in sizes}
        imsets=[[(s,hot[str(s)],f.resize((s,s),Image.Resampling.LANCZOS)) for s in sizes] for f in frames]
        cur=[make_cur(ims) for ims in imsets]
        expected=[[s,*hot[str(s)]] for s in sizes]
        for c in cur:
            if verify_cur(c)!=expected: raise ValueError("CUR metadata mismatch")
        blob=cur[0] if mode=="static" else make_ani(cur,ticks)
        if mode=="animated" and verify_ani(blob)!=(expected,ticks):
            raise ValueError("ANI metadata mismatch")
        filename=ROLES[role][0]+(".cur" if mode=="static" else ".ani")
        outputs[filename]=blob
        if mode=="animated" and len(sizes)>1:
            for i,s in enumerate(sizes):
                variant=make_ani([make_cur([ims[i]]) for ims in imsets],ticks)
                if verify_ani(variant)!=([[s,*hot[str(s)]]],ticks):
                    raise ValueError("Windows ANI variant metadata mismatch")
                windows_ani[f"{s}/{filename}"]=variant
        sources[role]=[manifest.parent/p for p in paths]
        comparison[role]={size: im for size, _, im in imsets[0]}
        meta={"file":filename,"mode":mode,"label":ROLES[role][0],"hotspots":hot,
              "durations_ms":[round(t*1000/60,3) for t in ticks] if mode=="animated" else []}
        result[role]=meta
        previews[role]={**meta,"frames":{str(s):[data_uri(ims[i][2]) for ims in imsets] for i,s in enumerate(sizes)}}
    # Build everything before creating output, so invalid input does not leave a partial pack.
    html=render_preview(previews)
    outdir.mkdir(parents=True,exist_ok=False)
    for name,blob in outputs.items(): (outdir/name).write_bytes(blob)
    (outdir/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    (outdir/"preview.html").write_text(html,encoding="utf-8")
    archive=package_output(outdir,outputs,result,sources,comparison,html,windows_ani)
    print(json.dumps({"output":str(outdir),"archive":str(archive),"roles":result},ensure_ascii=False))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path); p.add_argument("output",type=Path)
    a=p.parse_args()
    build(a.manifest.resolve(),a.output.resolve())
