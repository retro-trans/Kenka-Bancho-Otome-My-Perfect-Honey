"""Labels on the common scrolling credits. Unverified personal names stay in the source lettering."""
from PIL import Image, ImageFont, ImageDraw
import numpy as np
import cv2
from routes import caption

CAST = [
    (651,"Totomaru Minowa","KENN"), (696,"Takayuki Konparu","Shouta Aoi"),
    (742,"Rintaro Kira","Yoshimasa Hosoya"), (788,"Yuta Mirako","Tetsuya Kakihara"),
    (833,"Houoh Onigashima","Tomoaki Maeno"), (902,"Hikaru Onigashima","Tsubasa Yonaga"),
    (948,"Haruo Sakaguchi","Takashi Kondo"), (994,"Nozomi Kira","Tasuku Hatanaka"),
    (1062,"Muneo Hebikawa","Shota Chonan"), (1106,"Isamu Onigashima","Takahiro Fujiwara"),
    (1152,"Minoru Konparu","Yuka Maruyama"), (1198,"Kyoya Tatesato","Kenta Okuma")
]
ROLES = {
    1654:"Planning & Direction",1699:"Character Design & Art",1768:"Scenario",
    1859:"Scenario Support",1928:"Assistant Direction",1973:"Development Coordination",
    2019:"Development Manager",2065:"Scripting",2156:"Programming",2225:"Assistant Producer",
    2270:"Development Support",2339:"Supporting Character Design",2385:"Character Coloring",
    2590:"Event CG Coloring",2658:"Backgrounds",2864:"Design Coordination",2910:"UI Design",
    3024:"Opening Movie",3092:"Animation Production",3138:"Direction & Coordination",
    3184:"Storyboards & Key Art",3230:"Animation & Finishing",3298:"Production Coordination",
    3367:"Production Support",3435:"Ending Movie",3504:"Sound Production",3549:"Music",
    3722:"Vocals",3793:"Lyrics & Music",3816:"Arrangement & Guitar",3838:"Chorus",
    3884:"Recording Studio",3949:"Recording Engineers",4018:"Mixing Studio",4041:"Mixing Engineer",
    4163:"Vocals",4210:"Lyrics, Music & Arrangement",4255:"Recording & Mixing Studio",
    4279:"Recording & Mixing Engineer",4347:"Sound Direction",4416:"Casting",4461:"Audio Production",
    4530:"Voice Recording Studio",4597:"Engineers",4918:"Sound Effects",4986:"Quality Assurance",
    5032:"Manual & Packaging",5101:"Manga Series",5188:"Manga",5234:"Editorial Support",
    5349:"Marketing",5509:"Website",5555:"Licensing Director",5600:"Licensing",
    5691:"Sales",5829:"Project Support",5943:"Development Support",6057:"Special Thanks",6330:"With Support From",
    6849:"Producer",6918:"Executive Producer"
}
RIGHT = {
    2430:"Chiptune",2453:"Apollo Soft",2476:"KINSHA",2658:"Creep",2681:"Q-Plant",
    3092:"domerica",3253:"Shanghai M.C.C.",3722:"Totomaru Minowa (KENN)",
    3743:"Takayuki Konparu (Shouta Aoi)",3793:"Chiyomaru Shikura",3816:"Nao Harada",
    4530:"Kanon Studio",4986:"KINSHA",5032:"Qbist",5101:"Kenka Bancho Otome",
    5121:"A Battle Royale of Love",5143:"Hana to Yume / The Hana to Yume",
    5188:"Chie Shimada",5255:"Hana to Yume Editorial Team",5300:"Hana to Yume Editorial Team",
    6330:"Arts Vision",6376:"Ken Production",6422:"Dream Weaver",6445:"B-Box",
    6513:"Cheerio Japan",6559:"Hakusensha",6580:"Hana to Yume / The Hana to Yume",
    6758:"Shishiku Academy Board"
}
HEADINGS = {3676:"Opening Theme",3699:"TWO SOULS ~Toward a New Tomorrow~",
            4119:"Ending Theme",4142:"Life Goes On",6677:"Kenka Bancho Otome"}

SIZE = 16

def line(text,width):
    """Draw one row on a shared baseline. Only a row wider than its column gets smaller."""
    size=SIZE
    while True:
        # Draw at four times the size for smooth edges.
        font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",round(size*4))
        w=round(font.getlength(text)/4)
        if w<=width:break
        size-=.25
    tile=Image.new("RGBA",(w*4,80),(255,246,232,0))
    ImageDraw.Draw(tile).text((0,64),text,font=font,fill="#fff6e8",anchor="ls")
    return tile.resize((w,20),Image.Resampling.LANCZOS)

def make():
    canvas=Image.new("RGBA",(480,7550))
    font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",64)
    erase=np.zeros((7550,480),np.uint8)
    def put(y,text,side):
        if side=="left":
            x,r=4,200
            left,right=0,212
        elif side=="right":
            x,r=231,473
            left,right=219,480
        else:
            x,r=17,413
            left,right=0,480
        if y==6677:
            erase[y-61:y+61,left:right]=255
            caption(canvas,text,(x,y-24,r,y+24),font,"#fff4d4",center=True)
            return
        erase[y-11:y+12,left:right]=255
        if not text:return
        tile=line(text,r-x)
        if side=="left":
            x=r-tile.width
        elif side=="center":
            x+=(r-x-tile.width)//2
        canvas.alpha_composite(tile,(x,y-10))
    for y,char,actor in CAST:
        put(y,char,"left")
        put(y,actor,"right")
    for y,role in ROLES.items():put(y,role,"left")
    for y,name in RIGHT.items():put(y,name,"right")
    for y,name in HEADINGS.items():put(y,name,"center")
    return np.array(canvas)[:,:,[2,1,0,3]],erase

def render(frame,n,roll):
    if n<38 or n>3660:return
    overlay,erase=roll
    y=round(n*1.9)
    region=frame[:,480:]
    mask=erase[y:y+544]
    if not mask.any():return
    # Restrict removal to the pale printed lettering. Keep the artwork and unverified names.
    mask=cv2.bitwise_and(mask,(region.min(axis=2)>120).astype(np.uint8)*255)
    if 6100<y<6740:
        lo=max(0,6616-y)
        hi=min(544,6738-y)
        if lo<hi:mask[lo:hi,95:343]=255
    mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
    # Long roles can extend past the centerline in the original movie.
    if mask[:,:3].any():
        left=frame[:,450:480]
        extra=np.zeros((544,30),np.uint8)
        for pos in (1699,2225,4255,4279,6849,6918):
            if -12<=pos-y<=555:
                span=slice(max(0,pos-y-11),min(544,pos-y+12))
                extra[span]=(left[span].min(axis=2)>120)*255
        left[:]=cv2.inpaint(left,cv2.dilate(extra,np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA)
    region[:]=cv2.inpaint(region,mask,3,cv2.INPAINT_TELEA)
    tile=overlay[y:y+544]
    yi,xi=np.nonzero(tile[:,:,3])
    a=tile[yi,xi,3:4].astype(np.int32)
    region[yi,xi]=(tile[yi,xi,:3]*a+region[yi,xi]*(255-a)+127)//255
