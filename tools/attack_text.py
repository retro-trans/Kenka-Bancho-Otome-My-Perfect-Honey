"""English battle hit captions and the static startup notice."""
from io import BytesIO
import json
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2
from dialog import PATH, WORK, stream, check
from routes import read, write, caption

CAPTIONS={
    "01toto":("Right there!","You're wide open!","This ends now!"),
    "02konp":("Too slow!","Take this seriously!","Finishing blow!"),
    "03kira":("Too naive!","You can't dodge this!","I'll end this!"),
    "04mira":("No getting away!","How many hits can you take?","Brace yourself!"),
    "05houo":("Come at me!","Is that all?","Let's go out with a bang!"),
    "07hebi":("Nice, nice!","Take that!","You're so weak!"),
    "21gakA":("Heh, I'm on a roll!","Victory's mine!","Give me more!"),
    "22gakB":("I'm doing pretty well!","Is that all you've got?","Not done yet!"),
    "27sifB":("Let's finish this!","I'm on fire today!","Don't let your guard down!"),
    "27yakA":("Still wanna fight?","Where's your spirit, huh?!","Ready for a nap?"),
    "99ichmir":("Don't give up yet!","Where's your energy?!","Hehe, here's more!"),
    "99ichtot":("Nice punching bag.","You just won't quit.","Heh, won't fight back?!")
}
NOTICE=["Notice","Online distribution of this game without the rights holder's permission",
        "and knowingly downloading an illegally distributed copy",
        "are strictly prohibited by law.","Thank you for your understanding and cooperation."]

def notice(face):
    im=Image.new("RGB",(960,544),"black")
    caption(im,NOTICE[0],(10,139,950,172),face,"white",center=True)
    for y,line in zip([212,249,285,341],NOTICE[1:]):
        caption(im,line,(26,y,934,y+23),face,"white",center=True)
    return im

def attack(im,text,face):
    pixels=np.array(im)
    mask=((pixels[:,:,0]<150)|(pixels[:,:,1]>175)).astype(np.uint8)*255
    mask=cv2.dilate(mask,np.ones((9,9),np.uint8))
    mask[:28,:]=0
    mask[159:,:]=0
    restored=cv2.inpaint(pixels[:,:,:3],mask,7,cv2.INPAINT_TELEA)
    body=Image.fromarray(restored).convert("RGBA")
    body.putalpha(im.getchannel("A"))
    limit=im.getbbox()[2]
    tile=Image.new("RGBA",(limit-75,92))
    caption(tile,text,(4,10,tile.width-5,81),face,"black",stroke=1,edge="#ffb447")
    tile=tile.rotate(-2,resample=Image.Resampling.BICUBIC)
    body.alpha_composite(tile,(46,46))
    return body

def append(env,atlas,expected):
    font=next(o.read() for o in env.objects if o.type.name=="Font")
    face=ImageFont.truetype(BytesIO(bytes(font.m_FontData)),98)
    labels=[]
    views=Image.new("RGB",(1200,1080),"#999999")
    selected=sorted((o for o in env.objects if o.type.name=="Texture2D" and
                    ("_text0" in o.peek_name() or o.peek_name()=="attention")),key=lambda o:o.peek_name())
    for i,obj in enumerate(selected):
        tex=obj.read()
        info=tex.m_StreamData
        name=tex.m_Name
        data=bytearray(stream(PATH,info.offset,info.size))
        if name=="attention":
            check((tex.m_TextureFormat,tex.m_Width,tex.m_Height)==(3,960,544),"Unexpected notice")
            im=notice(face)
            im.save(WORK/"qa"/"notice-en.png")
        else:
            check((tex.m_TextureFormat,tex.m_Width,tex.m_Height)==(5,960,184),"Unexpected attack art")
            text=CAPTIONS[name.split("_")[0]][int(name[-1])-1]
            im=attack(read(data,0,960,184),text,face)
            preview=im.resize((400,77),Image.Resampling.LANCZOS)
            views.paste(preview,(400*(i%3),90*(i//3)),preview)
            labels.append(dict(id=name,path_id=obj.path_id,en=text))
        write(data,0,im)
        check(len(data)==info.size,"Texture length changed")
        info.offset=1035272192+len(atlas)
        tex.save()
        expected[obj.path_id]=obj.data
        atlas+=data
    check(len(labels)==36,"Missing hit captions")
    views.save(WORK/"qa"/"attack-en.png")
    (WORK/"ui"/"attack-text.json").write_text(json.dumps(labels,indent=2),encoding="utf8")
    return atlas
