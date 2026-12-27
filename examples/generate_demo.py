"""Generate original geometric sample cursors for every role (no external assets)."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
roles=["normal","text","link","busy","size-ns","size-we","size-nwse","size-nesw","move","unavailable","working","precision"]
def line(d,xy,color="#20304d",w=8): d.line(xy,fill=color,width=w)
def arrow(d,a,b):
    line(d,[a,b],w=9)
    import math
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    p=[(int(b[0]-18*math.cos(angle+off)),int(b[1]-18*math.sin(angle+off))) for off in [-.56,.56]]
    d.polygon([b,*p],fill="#20304d")
def mascot(d,x=78,y=80):
    d.rounded_rectangle([x-25,y-22,x+25,y+22],12,fill="#4b9eea",outline="#20304d",width=4)
    d.ellipse([x-12,y-5,x-5,y+3],fill="#fff");d.ellipse([x+5,y-5,x+12,y+3],fill="#fff")
def draw(role,i):
    im=Image.new("RGBA",(128,128));d=ImageDraw.Draw(im)
    hot=(64,64)
    if role=="link":
        # A recognisable pointing glove: the raised index fingertip is the click point.
        hot=(38,8)
        hand=[(28,19),(28,10),(33,6),(43,6),(48,10),(48,49),
              (53,41),(64,41),(69,48),(69,49),(74,45),(83,46),(89,52),
              (94,52),(101,57),(102,72),(95,86),(84,102),(43,102),
              (29,89),(10,67),(10,59),(16,53),(24,54),(28,62)]
        d.polygon(hand,fill="#fff")
        d.line(hand+[hand[0]],fill="#20304d",width=5,joint="curve")
        for fingers in [[(48,49),(48,66)],[(69,49),(69,65)],[(89,52),(89,67)]]:
            d.line(fingers,fill="#20304d",width=4)
        mascot(d,66,104)
    elif role in ("normal","working"):
        hot=(13,13)
        d.polygon([(13,13),(24,82),(42,53),(66,45)],fill="#fff",outline="#20304d",width=5)
        mascot(d,91,91)
        if role=="working":
            # Keep the click arrow and signal background work with an hourglass.
            d.line([(78,21),(110,21)],fill="#20304d",width=5);d.line([(78,59),(110,59)],fill="#20304d",width=5)
            d.line([(80,22),(80,32),(94,40),(108,32),(108,22)],fill="#20304d",width=4,joint="curve")
            d.line([(80,58),(80,48),(94,40),(108,48),(108,58)],fill="#20304d",width=4,joint="curve")
            sand=5+i*3;d.polygon([(84,25),(104,25),(94,max(27,39-sand))],fill="#dbad55");d.polygon([(84,55),(104,55),(94,55-sand)],fill="#dbad55")
    elif role=="busy":
        d.arc((24,24,104,104),i*90,i*90+265,fill="#2d88dd",width=12);mascot(d,64,64)
    elif role=="text":
        line(d,[(64,18),(64,110)]);line(d,[(44,18),(84,18)]);line(d,[(44,110),(84,110)]);mascot(d,95,86)
    elif role=="precision":
        line(d,[(64,12),(64,116)]);line(d,[(12,64),(116,64)]);mascot(d,96,96)
    elif role=="unavailable":
        d.ellipse((22,22,106,106),outline="#cb4753",width=12);line(d,[(37,91),(91,37)],"#cb4753",12)
    else:
        pairs={"size-ns":[(64,12),(64,116)],"size-we":[(12,64),(116,64)],"size-nwse":[(18,18),(110,110)],"size-nesw":[(110,18),(18,110)],"move":[(64,12),(64,116),(12,64),(116,64)]}
        for p in pairs[role]:arrow(d,(64,64),p)
        d.ellipse((56,56,72,72),fill="#4b9eea",outline="#20304d",width=3)
    return im,hot
items=[]
for role in roles:
    animated=role in ("busy","working");frames=[]
    for i in range(4 if animated else 1):
        im,hot=draw(role,i);name=f"{role}-{i}.png";im.save(out/name);frames.append(name)
    items.append({"role":role,"mode":"animated" if animated else "static","frames":frames,"hotspot":list(hot),"durations_ms":[120]*len(frames)})
(out/"config.json").write_text(json.dumps({"cursors":items},indent=2),encoding="utf-8")
