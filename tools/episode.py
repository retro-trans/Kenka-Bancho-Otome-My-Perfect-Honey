"""Bonus anime overlays. Times in seconds refer to the original audio clock."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from routes import caption
from scenario import WORK, check
from movies import overlay, plate

OPENING=[
    (1077,1197,(79,111,893,444),["KENKA BANCHO OTOME","GIRL BEATS BOYS"]),
    (1208,1307,(42,28,395,163),["Original Game   Spike Chunsoft","Series Producer   渡辺 一弘"]),
    (1208,1307,(608,407,948,528),["Original Concept   Ai Ito","Series Composition   Natsuko Takahashi"]),
    (1313,1421,(37,25,309,200),["Planning","李 豪凌   櫻井 光俊","鶴田 直一   作野 賢一郎"]),
    (1313,1421,(612,439,939,517),["Production Supervisor   平光 昌寛"]),
    (1432,1528,(211,140,750,400),["Character Design & Animation Direction   Majiro",
           "Supporting Character Design   Akane Yano","Original Character Design   Kinako Kuromitsu"]),
    (1555,1645,(240,144,720,401),["Art Direction & Design   池田 裕輔","Color Design   Yoko Suzuki","Prop Design   北山 景子"]),
    (1662,1788,(38,49,326,114),["Sound Director   森下 広人"]),
    (1662,1788,(544,355,950,523),["Sound Effects   上野 励","Recording   白鳥 陽一","Sound Producer   岡 智寛"]),
    (1815,1926,(248,61,712,482),["Music   隼兎","Opening Theme","Love Sniper","Vocals   Love Desire",
           "Lyrics, Music & Arrangement   隼兎","Music Producer   杉本 和寛"]),
    (1968,2041,(552,303,940,529),["Editing   西山 茂","Photography Director   高津 純平","CG Director   後藤 優一","studio A-CAT"]),
    (2070,2189,(357,355,950,531),["Animation Producers   座間 淳平   山浦 貴法","Animation Production   project No.9 × A-Real"]),
    (2201,2316,(245,159,718,385),["Producers","遠藤 哲也    篠田 里奈","佐藤 俊亮    阿尾 義雄"]),
    (2328,2453,(247,215,739,333),["Direction & Storyboards","齋藤 德明"]),
    (2328,2453,(78,472,884,526),["© Spike Chunsoft Co., Ltd. / Shishiku Academy Board. All rights reserved."]),
    (2470,2523,(553,453,944,530),["#1   One Shot, One Encounter"])
]
ROLL=[
    (10250,10,"Screenplay"),(10250,30,"Natsuko Takahashi"),
    (10250,156,"Hinako Nakayama       Hibiku Yamamura"),(10250,181,"Totomaru Minowa       KENN"),
    (10250,206,"Takayuki Konparu       Shouta Aoi"),(10250,231,"Hikaru Onigashima       Tsubasa Yonaga"),
    (10250,266,"Toshiya Murata       Toshiyan (Love Desire)"),(10250,291,"Tora Tanaka       Tora* (Love Desire)"),
    (10250,316,"Sakuya Nakajima       sakuya. (Love Desire)"),(10250,341,"Kenta Shimamura       kenty (Love Desire)"),
    (10250,376,"Punk 1       石原 優"),(10250,401,"Punk 2       雨澤 祐貴"),(10250,426,"Punk 3       足立 優樹"),
    (10250,510,"Animation Director"),(10400,103,"Action Supervisor"),(10400,158,"Key Animation"),
    (10400,272,"Second Key Animation"),(10400,417,"Animation Check"),(10400,472,"In-Betweens"),
    (10550,215,"Color Coordination & Check"),(10550,270,"Finishing"),(10550,475,"Backgrounds"),
    (10700,92,"Photography"),(10700,167,"Photography Support"),(10700,242,"Special Effects"),
    (10700,398,"Sound Production"),(10700,478,"Recording Studio"),(10850,95,"Assistant Editor"),
    (10850,150,"Editing Studio"),(10850,220,"Online Editing"),(10850,275,"Online Studio"),
    (10850,355,"Title Logo"),(10850,435,"Character Calligraphy"),(11000,54,"Ending Theme"),
    (11000,90,"Gankou Signal"),(11000,132,"Vocals   Love Desire"),(11000,173,"Lyrics, Music & Arrangement   隼兎"),
    (11000,234,"Opening & Ending Animation"),(11000,262,"Direction & Ending Masks"),(11000,318,"Ending Character Animation"),
    (11000,373,"Opening CGI"),(11000,447,"Ending Backgrounds"),(11150,40,"Photography"),
    (11150,95,"Production Coordination"),(11150,174,"Publicity"),(11150,230,"Publicity Support"),
    (11150,285,"International Publicity"),(11150,345,"Event Support"),(11150,400,"Website"),
    (11150,479,"Print Design"),(11320,36,"Planning Support"),(11320,115,"Production Management"),
    (11320,170,"Design Coordination"),(11320,225,"Production Coordination"),(11320,295,"Production"),
    (11320,415,"Supervision"),(11320,535,"Episode Direction"),(11450,155,"Naomichi Yamato")
]

def render_captions():
    font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",29)
    result=[]
    last=0
    for row in (WORK/"translation/en/episode.tsv").read_text(encoding="utf-8-sig").splitlines():
        if not row:continue
        start,stop,words=row.split("\t")
        start,stop=map(float,(start,stop))
        check(last<=start<stop and stop-start<=7,"Bad caption timing "+row)
        last=stop
        lines=words.split("|")
        check(len(lines)<=2,"Too many lines")
        im=Image.new("RGBA",(960,100))
        if 235.8<=start<241:
            result.append((start,stop,None))
            continue
        pen=ImageDraw.Draw(im)
        for i,line in enumerate(lines):
            length=font.getlength(line)
            face=font.font_variant(size=min(29,int(882*29/length)))
            check(face.size>=23,"Too wide "+line)
            pen.text((480,58-34*(len(lines)-i-1)),line,font=face,fill="white",
                     stroke_width=3,stroke_fill="#101013",anchor="ms")
        result.append((start,stop,np.array(im)[:,:,[2,1,0,3]]))
    return result

def renderer():
    font=ImageFont.truetype("C:/Windows/Fonts/meiryob.ttc",62)
    cards=[(start,end,plate(lines,box,font)) for start,end,box,lines in OPENING]
    for start,stop,box,lines in [
        (530,646,(187,192,770,352),["SHISHIKU ACADEMY"]),
        (3140,3275,(170,87,785,426),["Entrance Ceremony","Gymnasium   →","Leave your bags at reception"]),
        (5646,5770,(490,301,945,521),["First Year   •   Class Sumire","Totomaru Minowa"]),
        (9886,10022,(490,301,945,521),["First Year   •   Class Sumire","Hikaru Onigashima"]),
        (11430,11507,(72,476,938,530),["© Spike Chunsoft Co., Ltd. / Shishiku Academy Board. All rights reserved."])
    ]:
        cards.append((start,stop,plate(lines,box,font)))
    definition=Image.new("RGB",(425,249),"#fafafa")
    caption(definition,"TAIMAN",(14,2,410,93),font,"black",center=True)
    caption(definition,"A one-on-one fight.",(14,122,409,158),font,"black",center=True)
    caption(definition,'Example   “Let’s settle this one-on-one.”',(15,166,410,200),font,"black",center=True)
    definition=np.array(definition)[:,:,::-1]
    subs=render_captions()
    roll=[]
    for n,y,label in ROLL:
        tile=Image.new("RGBA",(470,21),(24,17,23,245))
        caption(tile,label,(5,2,465,19),font,"white",center=True)
        roll.append((n,y,np.array(tile)[:,:,::-1][:,:,[1,2,3,0]]))
    def paint(frame,n):
        for start,end,card in cards:
            if start<=n<end:overlay(frame,card)
        if 5165<=n<5290:
            frame[148:397,514:939]=definition
        if 10090<=n<11507:
            for reference,cy,tile in roll:
                top=round(cy+(reference-n)*3.1)-10
                if top>=544 or top<=-21:continue
                y=max(0,top)
                part=tile[y-top:min(21,544-top)]
                frame[y:y+len(part),245:715]=part[:,:,:3]
        time=(n+2)*1001/24000
        for start,end,tile in subs:
            if start<=time<end:
                if tile is not None:
                    overlay(frame[365:465],tile)
                break
    return paint
