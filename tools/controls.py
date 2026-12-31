"""Translate the controller reference and the dialogue menu in the game resource stream."""
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from dialog import decoder, etcpak, stream, PATH, WORK, check
from routes import caption, read, write

def guide(im,face):
    draw=ImageDraw.Draw(im)
    draw.rectangle((23,10,220,61),fill="black")
    caption(im,"Controls",(25,11,216,57),face,"white",center=True)
    for y,text in [(44,"L / R"),(132,"D-Pad"),(220,"Face Buttons"),(362,"START / SELECT"),(436,"Left Stick Up")]:
        draw.rectangle((779,y-7,913,y+7),fill="#f45286")
        caption(im,text,(781,y-6,911,y+6),face,"white",center=True)
    labels=[(74,"Quick Save"),(98,"Quick Load"),(162,"Move Cursor / Select"),(186,"View History"),
            (250,"Open Menu"),(274,"View Controls"),(298,"Advance Text"),(322,"Hide Text Box"),
            (392,"Start / Stop Auto"),(416,"Start / Stop Skip"),(468,"Skip to Next Choice")]
    pixels=np.array(im)
    mask=np.zeros(pixels.shape[:2],np.uint8)
    for y,_ in labels:
        section=pixels[y-11:y+11,569:780]
        mask[y-11:y+11,569:780]=(section[:,:,0]<175).astype(np.uint8)*255
    im=Image.fromarray(cv2.inpaint(pixels,cv2.dilate(mask,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA))
    for y,text in labels:
        caption(im,text,(573,y-9,831,y+9),face,"black")
    ImageDraw.Draw(im).rectangle((872,515,927,539),fill="black")
    caption(im,"Back",(874,518,923,536),face,"white",center=True)
    return im

def menu(im,face,index):
    if index==7:
        labels=[(521,45,616,77,"SKIP ALL"),(704,45,800,77,"SKIP READ")]
        for x,y,r,b,text in labels:
            im.paste((0,0,0,0),(x,y,r,b))
            caption(im,text,(x+2,y+6,r-2,b-6),face,"#fff467",center=True)
    else:
        labels=[(90,179,190,206,"End Replay"),(92,343,190,370,"Load"),(385,775,484,802,"Options"),
                (659,896,758,923,"Save"),(385,939,484,966,"Title")]
        for x,y,r,b,text in labels:
            # Use the adjacent pink fill from the same sprite.
            fill=im.crop((x-27,y,x-3,b)).resize((r-x,b-y))
            im.paste(fill,(x,y))
            caption(im,text,(x+1,y+1,r-1,b-1),face,"white",stroke=3,edge="#b8003e",center=True)
        inactive=[(0,436,229,472,"Save"),(294,619,523,653,"End Replay"),(294,661,523,696,"Load"),
                  (570,989,799,1024,"Options"),(237,437,466,472,"Title")]
        for x,y,r,b,text in inactive:
            im.paste((0,0,0,0),(x,y,r,b))
            caption(im,text,(x+6,y+6,r-6,b-6),face,"#c29c64",center=True)
        labels.extend(inactive)
    return labels

def append(env,atlas,expected):
    start=1035272192
    face=next(o.read() for o in env.objects if o.type.name=="Font")
    face=ImageFont.truetype(BytesIO(bytes(face.m_FontData)),52)
    for key in (7,8,1563):
        obj=next(o for o in env.objects if o.path_id==key)
        tex=obj.read()
        info=tex.m_StreamData
        w,h=tex.m_Width,tex.m_Height
        blob=stream(PATH,info.offset,info.size)
        if key==1563:
            check((w,h,tex.m_TextureFormat)==(960,544,3),"Wrong controller guide")
            im=guide(read(blob,0,w,h,True),face)
            raw=bytearray(blob)
            write(raw,0,im)
        else:
            check(tex.m_TextureFormat==29,"Wrong controls format")
            raw=bytearray(decoder.unpack_crunch(blob))
            im=Image.frombytes("RGBA",(w,h),decoder.decode_bc3(raw,w,h),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            boxes=menu(im,face,key)
            enc=etcpak.compress_bc3(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),w,h)
            for x,y,r,b,_ in boxes:
                for row in range((h-b)//4,(h-y+3)//4):
                    left=row*w*4+x//4*16
                    right=row*w*4+(r+3)//4*16
                    raw[left:right]=enc[left:right]
            tex.m_TextureFormat=12
            tex.m_CompleteImageSize=len(raw)
        check(len(raw)==w*h*(3 if key==1563 else 1),"Unexpected texture length")
        info.offset=start+len(atlas)
        info.size=len(raw)
        tex.save()
        expected[key]=obj.data
        atlas+=raw
        im.save(WORK/"qa"/f"controls-{key}.png")
    return atlas
