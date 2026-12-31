"""Render face-off commands, result cards and playback controls in their original sprite bounds."""
import argparse
from io import BytesIO
import json
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from dialog import decoder, etcpak
from routes import caption, read, write
from scenario import APP, QA, PATH, WORK, archive, check, sha, UnityPy
from repack import RESOURCES
import numpy as np
import cv2

def member(n):
    return f"Media/sharedassets{n}.assets"

SOURCES = {Path(member(n)+".resS"):digest for n,digest in {
    5:"17a4b2e609dad4b0ce8ee81312af640f13acf99c16a7fc33ea86f03f312456dd",
    19:"f02ca5802c5d4ab7d9d1dcd9d31769448e569d64f3b53c1d7f480603e930a078",
    20:"f809810c1bf522f99c029197306f38f7d4a5ceed4090d92849405a3044578662",
    27:"57864da4c42f688f5f420be0577c551a6a91341a2258284e6c7fd19573dec1f0",
    28:"7392cf3012a4bc36e46a5cba0adfd251331c8975fa26c8c5635522b353c72524"
}.items()}
META = {19:"4a04155bba436690e066f8235a4910a7902ce737ac0c2fce5aed71742eba845f",
        27:"6492486601530fe42ee01d889c4d1747670e70020ad6e8f0e4c5edc112504b2e",
        28:"a6c97786e98e85ef468eeb12d4262a54d973b13d2d0592d6f690ca919e47080b"}
LABELS = {"笑":("LAUGH","#ea611e"),"冷":("COOL","#008ddc"),"覚":("FOCUS","#8451d4"),
          "殴":("P","#a82c22"),"り":("U","black"),"か1":("N","black"),"か2":("C","black"),
          "る":("H","black"),"怒":("RAGE","#e6501a"),"恋":("LOVE","#e86491"),
          "嘲":("MOCK","#e24fda"),"漢":("GUTS","#2890e7"),"技":("SKILL","#e99931"),
          "気":("SPIRIT","#209de2"),"勝":("W","#bf801d"),"利":("IN","#bf801d"),
          "敗":("LO","#8650d6"),"北":("SE","#8650d6")}

# Glow sprites that kept the outline of the original character.
GLOWS = {"気2":("#1c4cff",(82,112,190,160)),"冷2":("white",(82,112,190,160)),
         "笑_1_2":("#ff9b9b",(54,84,158,130)),"漢_5_2":("#35f4ff",(14,48,124,93)),
         "気_2_2":("white",(4,34,104,76)),"気_1_2":("#2f62ff",(70,104,175,147))}

import scene_types

def scene_labels(source):
    changes={}
    for number,ids in {21:[81],22:[97],23:[97],24:[51],25:[87],28:[116,127,160]}.items():
        key=f"Media/level{number}"
        data=source[key]
        env=UnityPy.load(data)
        for obj in env.objects:
            if obj.path_id not in ids:
                continue
            check(obj.type.name=="MonoBehaviour","Unexpected label type")
            old=obj.get_raw_data()
            size=int.from_bytes(old[252:256],"little")
            check(len(old)==256+(size+3)//4*4,"Unexpected label length")
            jp=old[256:256+size].decode()
            en={"立ち上がる":"Get back up","諦める":"Give up","勝ったことにする":"Count it as a win",
                "壊す\nただそれだけだ":"I'll break you.\nThat's all."}[jp].encode()
            obj.set_raw_data(old[:252]+len(en).to_bytes(4,"little")+en.ljust((len(en)+3)//4*4,b"\0"))
        out=scene_types.restore(data,env.file.save())
        restored=UnityPy.load(out)
        check({o.path_id:o.get_raw_data() for o in restored.objects}==
              {o.path_id:o.data if o.path_id in ids else o.get_raw_data() for o in env.objects},
              "Battle scene readback failed")
        changes[key]=out
    return changes

def option_spacing(source):
    """Narrow the four taunt options to their bubbles and use the reply bubbles' 0.6 line spacing."""
    key="Media/level20"
    env=UnityPy.load(source[key])
    ids={311,320,332,398,204,212,223,294}
    changed=set(ids)
    for obj in env.objects:
        if obj.path_id not in ids:
            continue
        old=obj.get_raw_data()
        if obj.type.name=="RectTransform":
            check(len(old)==108 and struct.unpack("<2f",old[-16:-8])==(300,150),"Unexpected option box")
            obj.set_raw_data(old[:-16]+struct.pack("<f",172)+old[-12:])
            ids.remove(obj.path_id)
            continue
        check(obj.type.name=="MonoBehaviour" and len(old)==256 and old[248:252]==b"\0\0\x80?","Unexpected option text")
        obj.set_raw_data(old[:248]+struct.pack("<f",0.6)+old[252:])
        ids.remove(obj.path_id)
    check(not ids,"Missing taunt options")
    out=scene_types.restore(source[key],env.file.save())
    check({o.path_id:o.get_raw_data() for o in UnityPy.load(out).objects}=={o.path_id:o.data if o.path_id in
          changed else o.get_raw_data() for o in env.objects},"Option scene readback failed")
    return {key:out}

def store_blocks(stream,info,raw,im,boxes,alpha=True):
    w,h=im.size
    encode=etcpak.compress_bc3 if alpha else etcpak.compress_bc1
    stride=16 if alpha else 8
    enc=encode(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),w,h)
    for x,top,r,b in boxes:
        for row in range((h-b)//4,(h-top+3)//4):
            left=(row*w//4+x//4)*stride
            right=(row*w//4+(r+3)//4)*stride
            raw[left:right]=enc[left:right]
    stream[info.offset:info.offset+info.size]=raw

def effects(meta,stream,face):
    env=UnityPy.load(meta)
    for index in (6,7):
        tex=next(o.read() for o in env.objects if o.path_id==index)
        info=tex.m_StreamData
        w,h=tex.m_Width,tex.m_Height
        raw=bytearray(stream[info.offset:info.offset+info.size])
        decode=decoder.decode_bc3 if index==6 else decoder.decode_bc1
        im=Image.frombytes("RGBA",(w,h),decode(raw,w,h),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        boxes=[]
        for o in env.objects:
            if o.type.name!="Sprite":
                continue
            s=o.read(check_read=False)
            if s.m_RD.texture.path_id!=index or s.m_Name[0] not in LABELS:
                continue
            key=s.m_Name[0]
            text,edge=LABELS[key]
            if key=="殴":
                text="PUNCH"
            r=s.m_RD.textureRect
            x,y,width,height=map(round,(r.x,r.y,r.width,r.height))
            top=h-y-height
            box=(x,top,x+width,top+height)
            tile=Image.new("RGBA",(width,height))
            if s.m_Name in GLOWS:
                color,(left,upper,right,lower)=GLOWS[s.m_Name]
                if index==7:
                    tile.paste("black",(0,0,width,height))
                caption(tile,text,(left,upper,right,lower),face,color,stroke=12,edge=color,center=True)
                if index==7:
                    tile=tile.filter(ImageFilter.GaussianBlur(5))
                else:
                    # Blur coverage only, so the glow color stays clean at its edge.
                    alpha=tile.getchannel("A").filter(ImageFilter.GaussianBlur(5))
                    tile=Image.new("RGBA",(width,height),color)
                    tile.putalpha(alpha)
            elif index==6:
                if "_" in s.m_Name and s.m_Name not in ("嘲_1","殴_1_2","殴_2_2"):
                    continue
                ink="white" if s.m_Name.endswith("2") or s.m_Name=="嘲_1" else "black"
                if s.m_Name=="殴_1_2":
                    ink="#fff8d8"
                if s.m_Name=="殴_2_2":
                    caption(tile,text,(52,66,width-52,height-66),face,"#ff2020",stroke=5,edge="#ff2020",center=True)
                    tile=tile.filter(ImageFilter.GaussianBlur(10))
                else:
                    caption(tile,text,(2,6,width-2,height-6),face,ink,stroke=3,edge=edge,center=True)
            else:
                if s.m_Name not in ("気_1","漢_5","技_1","笑_1","冷_2","恋_1","覚_1","嘲_1_2","殴_1"):
                    continue
                tile.paste("black",(0,0,width,height))
                caption(tile,text,(60,80,width-60,height-80),face,edge,stroke=10,edge=edge,center=True)
                tile=tile.filter(ImageFilter.GaussianBlur(14))
            im.paste(tile,box)
            boxes.append(box)
        check(len(boxes)>0,"Missing effects")
        store_blocks(stream,info,raw,im,boxes,index==6)

def controls(n,stream,face):
    if n==5:
        im=read(stream,23104,960,90)
        draw=ImageDraw.Draw(im)
        draw.rectangle((0,22,959,89),fill="#181818")
        draw.polygon([(480,22),(482,0),(959,0),(959,22)],fill="#181818")
        for text,box in [("SELECT Close",(718,2,836,20)),("X End",(843,2,950,20)),
                         ("Square -30s",(12,55,157,81)),("L Stick Left -10s",(176,55,356,81)),
                         ("O Play / Pause",(390,55,570,81)),("L Stick Right +10s",(589,55,780,81)),
                         ("Triangle +30s",(792,55,947,81))]:
            caption(im,text,box,face,"white",center=True)
        write(stream,23104,im)
    else:
        im=read(stream,23330816,207,54)
        for text,box in [("Select",(50,24,108,52)),("OK",(151,24,206,52))]:
            im.paste((0,0,0,0),box)
            caption(im,text,(box[0]+2,28,box[2]-2,48),face,"white",stroke=2,edge="#a86206",center=True)
        write(stream,23330816,im)
    return im

def letters(n,meta,stream,face):
    check(sha(meta)==META[n],"Incorrect battle metadata")
    env=UnityPy.load(meta)
    obj=next(o for o in env.objects if o.path_id==(8 if n==19 else 2))
    tex=obj.read()
    info=tex.m_StreamData
    w,h=tex.m_Width,tex.m_Height
    payload=stream[info.offset:info.offset+info.size]
    raw=bytearray(decoder.unpack_crunch(payload) if tex.m_TextureFormat==29 else payload)
    check(len(raw)==w*h,"Unexpected block data")
    im=Image.frombytes("RGBA",(w,h),decoder.decode_bc3(raw,w,h),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    labels=[]
    for o in env.objects:
        if o.type.name!="Sprite":
            continue
        sprite=o.read(check_read=False)
        if not sprite.m_Name.startswith("文字_"):
            continue
        check(sprite.m_RD.texture.path_id==obj.path_id,"Wrong battle atlas")
        name=sprite.m_Name[3:]
        key=name if name=="か2" else name.removesuffix("2")
        text,edge=LABELS[key]
        rect=sprite.m_RD.textureRect
        x,y,width,height=map(round,(rect.x,rect.y,rect.width,rect.height))
        top=h-y-height
        box=(x,top,x+width,top+height)
        im.paste((0,0,0,0),box)
        ink="white" if name.endswith("2") and key!="か2" or n!=19 else "black"
        border=5 if n!=19 else 3
        angle=8 if key in ("笑","気","覚","殴","る","嘲","敗","勝") else -8
        tile=Image.new("RGBA",(width,height))
        cap=round(height*(0.72 if len(text)<3 else 0.58))
        left,right=4,width-4
        if key in ("笑","冷","怒","嘲","気","覚","技","漢","恋"):
            # Laugh, Love and Mock use the left slot.
            left,right=19,width-36
            if key in ("気","覚"):
                # The hair covers the right end of the top slot.
                left,right=8,width-54
            elif key=="漢":
                left,right=19,width-58
            elif key in ("冷","怒","技"):
                # The cheek covers the left end of the right slot.
                left,right=36,width-38
        caption(tile,text,(left,(height-cap)//2,right,(height+cap)//2),face,ink,stroke=border,edge=edge,center=True)
        im.alpha_composite(tile.rotate(angle,resample=Image.Resampling.BICUBIC),(x,top))
        labels.append(dict(id=sprite.m_Name,box=box,en=text))
    check(len(labels)==(23 if n==19 else 2),"Missing battle labels")
    enc=etcpak.compress_bc3(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),w,h)
    for item in labels:
        x,top,r,b=item["box"]
        for row in range((h-b)//4,(h-top+3)//4):
            left=row*w*4+x//4*16
            right=row*w*4+(r+3)//4*16
            raw[left:right]=enc[left:right]
    if n==19:
        stream[info.offset:info.offset+info.size]=raw
    else:
        old=obj.get_raw_data()
        info.offset,info.size=len(stream),len(raw)
        tex.m_TextureFormat=12
        tex.m_CompleteImageSize=len(raw)
        tex.save()
        check(meta.count(old)==1 and len(old)==len(obj.data),"Unexpected result metadata")
        meta=meta.replace(old,obj.data)
        restored=next(o for o in UnityPy.load(meta).objects if o.path_id==2).read()
        check((restored.m_StreamData.offset,restored.m_StreamData.size,restored.m_TextureFormat)==
              (len(stream),len(raw),12),"Wrong result texture")
        stream.extend(raw)
    return meta,im,labels

def timer(stream, face):
    im=read(stream,789128,170,152)
    rgb=np.array(im.convert("RGB"))
    mask=np.zeros((152,170),np.uint8)
    for x,y,r,b in [(39,22,88,54),(96,96,141,143)]:
        mask[y:b,x:r]=(rgb[y:b,x:r,1]<130)*255
    cleaned=cv2.inpaint(rgb,cv2.dilate(mask,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
    result=Image.fromarray(cleaned).convert("RGBA")
    result.putalpha(im.getchannel("A"))
    for label,box in [("LEFT",(34,24,91,51)),("sec",(91,103,140,135))]:
        tile=Image.new("RGBA",(box[2]-box[0],box[3]-box[1]))
        caption(tile,label,(3,3,tile.width-3,tile.height-3),face,"#84561e",center=True)
        result.alpha_composite(tile.rotate(-9,resample=Image.Resampling.BICUBIC),box[:2])
    write(stream,789128,result)
    result.save(WORK/"qa"/"timer-en.png")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    assets=dict(archive(PATH))
    font=next(o.read() for o in UnityPy.load(assets[RESOURCES]).objects if o.type.name=="Font")
    face=ImageFont.truetype(BytesIO(bytes(font.m_FontData)),180)
    for n in (5,19,20,27,28):
        path=Path(member(n)+".resS")
        stream=bytearray((APP/path).read_bytes())
        check(sha(stream)==SOURCES[path],"Wrong source "+str(path))
        if n==20:
            timer(stream,face)
        if n in (5,19):
            guide=controls(n,stream,face.font_variant(size=32))
            guide.save(WORK/"qa"/f"guide-{n}.png")
        if n in META:
            meta,im,labels=letters(n,assets[member(n)],stream,face)
            if n==19:
                effects(meta,stream,face)
            preview=Image.new("RGBA",im.size,"#858585")
            preview.alpha_composite(im)
            preview.thumbnail((850,850))
            preview.save(WORK/"qa"/f"battle-{n}.png")
            if args.write:
                (WORK/"ui"/f"battle-{n}.json").write_text(json.dumps(labels,indent=2,ensure_ascii=False),encoding="utf8")
                if n!=19:
                    (QA/f"battle-{n}.assets").write_bytes(meta)
        print(path,sha(stream))
        if args.write:
            (QA/path).parent.mkdir(exist_ok=True,parents=True)
            (QA/path).write_bytes(stream)

if __name__=="__main__":
    main()
