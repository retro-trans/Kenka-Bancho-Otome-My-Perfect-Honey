"""Replace readable location signs in the original RGB backgrounds."""
import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from routes import caption, read, write
from dialog import WORK, PATH, stream, check

SIGNS = {
    "bg13":("Shishiku Academy",[(820,350),(929,350),(929,374),(820,374)],"#f5f1eb","#38333d"),
    "bg16":("Ayanari Station",[(523,108),(677,134),(677,175),(523,155)],"white","#727688"),
    "bg19":("Shirokumart",[(277,48),(494,78),(494,116),(277,88)],"#00a3ee","#e7ecf2"),
    "bg25":("Give It Your All",[(13,-20),(152,63),(144,120),(8,50)],"#2a2324","#faf9f9"),
    "bg43":("Nurses' Station",[(747,83),(993,60),(993,106),(747,127)],"white","#b8b49f"),
    "bg65":("Cherry Blossoms at Night",[(781,172),(875,148),(875,187),(781,207)],"#f7edf6","#272e3e")
}

def replace(im,sign,face):
    text,points,ink,paper=sign
    h,w=im.height,im.width
    tile=Image.new("RGB",(532,116),paper)
    caption(tile,text,(12,8,520,108),face,ink,center=True)
    mat=cv2.getPerspectiveTransform(np.float32([(0,0),(531,0),(531,115),(0,115)]),np.float32(points))
    label=cv2.warpPerspective(np.array(tile),mat,(w,h))
    mask=cv2.warpPerspective(np.full((116,532),255,np.uint8),mat,(w,h))
    im.paste(Image.fromarray(label),mask=Image.fromarray(mask))
    return im

def append(env,atlas,expected):
    font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",80)
    sheet=Image.new("RGB",(700,540),"#555")
    index=0
    for obj in sorted(env.objects,key=lambda item:item.peek_name() if item.type.name=="Texture2D" else ""):
        if obj.type.name!="Texture2D" or obj.peek_name()[:4] not in SIGNS:continue
        tex=obj.read()
        name=tex.m_Name
        info=tex.m_StreamData
        check((tex.m_Width,tex.m_Height,tex.m_TextureFormat)==(998,582,3),"Unexpected background")
        data=bytearray(stream(PATH,info.offset,info.size))
        im=replace(read(data,0,998,582,True),SIGNS[name[:4]],font)
        write(data,0,im)
        check(len(data)==info.size,"Unexpected RGB size")
        info.offset=1035272192+len(atlas)
        tex.save()
        expected[obj.path_id]=obj.data
        atlas+=data
        points=SIGNS[name[:4]][1]
        xs,ys=zip(*points)
        crop=im.crop((max(0,min(xs)-12),max(0,min(ys)-12),min(998,max(xs)+12),max(ys)+12))
        crop.thumbnail((224,125))
        sheet.paste(crop,(index%3*230,index//3*130))
        index+=1
    check(index==9,"Missing sign")
    sheet.save(WORK/"qa"/"signs.png")
    return atlas
