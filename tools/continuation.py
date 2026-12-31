"""Second slice in each of the two opening scenes."""
import argparse
import json
from scenario import WORK, TRANSLATION, check

UFN = """Huh?
You stepped on something, Totomaru.
Something? Uh...
I'm pretty sure that's a person.
Whoa?!
I've never seen anyone passed out at school.
Most people never see that anywhere.
Ugh... It hurts... You're heavy...
You okay?
I'm off you now. Come on, stay with us!
Thank you...
But this crushing sadness
will never go away...
W-Well, let me give you a hand.
Here, stand up.
Sorry...
Wait, you're...!!
?!
You're the guy who beat the first and second years
in just one term, right?
Hikaru Onigashima-kun!!
Oh, yes. I'm Hikaru Onigashima.
Hey, hey, what year are you in?
What do you want with our boss?
I'm a second-year.
I'm no good in a fight, so go easy on me, please.
Oh, right. Hey, senpai.
That was a quick turnaround...
Why was a second-year lying
outside a first-year classroom?
Well... It's a long story...
A long story...?
Hikaru Onigashima-kun, top of the first years...
I need your help!!
What, me?!
Yes!
You're the only one who can do it, Hikaru-kun!
I'll get on my knees, anything! Please!
I don't think a guy should be so quick
to get down on his knees.
Then you want money?!
I don't have much...
No, no!
I'm not going to take your money!
What do you need help with, anyway?
Well... It's easier if I show you.
Please follow me!
So we followed him like he said,
but what the heck's he planning to do in the gym?
You little punk,
you'd better not be setting Hikaru up
to get his ass kicked!
O-Of course I'm not!
Just give me a minute to set up...!
Set up?
I mean, this couldn't look any shadier.
Are you really gonna do him this favor?
Well, I won't know until
he tells us what it's about...
I just feel like I can't leave him like this.
What's so special about him?
Well, um... He looks weak.
Oh.
I see.
That could be part of the trap!
Don't let your guard down!
But even though he goes to Shishiku,
he doesn't look like a delinquent.
He seems like a pretty normal guy.
He's solidly built, though.
I'd say he works out quite a bit...
Here it comes, Hikaru-kun!!
What?!
What?!
Hikaru! Look out!!
Whoa! A ball?!
Hah!
Whoa. Hikaru kicked it back.
Why would he...?
Hey, asshole! I knew it was a trap!!
"""

TOTO = """It's been a week since Totomaru and I
started walking to school together like this.
We used to walk side by side as friends,
but now we're a couple.
It's a little embarrassing, but I'm happy.
(If I gushed like that to Hikaru, he'd kill me.)
I'd already beaten the first and second years,
so when I told everyone about Hinako Nakayama,
Hikaru didn't get all that mad.
I'd already beaten the first and second years,
so when I told everyone about [主人公] Nakayama,
Hikaru didn't get all that mad.
(...Well, at first, anyway.)
Speaking of Hikaru, he showed up yesterday
at school for once, and man, did he kick up a fuss.
Huh?
He was snapping at everybody in class.
Don't talk to me, your hair's gross,
your very existence pisses me off...
That last one's pretty unfair...
Well, I'm getting used to it.
It'd be a big help if he'd
tone it down a little, though.
I'll tell him. Well, I'd like to, but
Hikaru's so on edge right now
that one wrong word might set him off...
Yeah.
He must really hate Shishiku.
I love that place.
Me too.
If Shishiku went coed, I'd transfer back in a flash.
No, that's...
Honestly, I'd rather you didn't.
Huh? Why not?
I'd love to go to school with you,
but the way the guys at Shishiku reacted
when they found out you were a girl... Man...
W-What's wrong?
...You really have no idea
how much those guys like you, do you?
Huh? Everyone was rooting for me
whether I was a boy or a girl.
That much was clear that day.
To win over Totomaru's dad,
I told everyone my real name and that I was a girl.
The whole school accepted me without a fuss.
It didn't matter whether I was a boy or a girl.
They all agreed
I was the boss of Shishiku.
That still means so much to me.
That's not what I meant...
Well, I guess you're right in a way.
I looked up at Totomaru.
He smiled back, his eyebrows drooping.
...If something's bothering you,
I'd like you to tell me straight.
Look...!
You're incredibly cute,
and on top of that you're incredibly sweet.
If you went back to those hungry guys at Shishiku,
who knows what they'd do to you?
I'd be worried sick. Seriously, don't!!
Whew...
I got it all out in one go this time.
...You get it, Hinako?
Whew...
I got it all out in one go this time.
...You get it, [主人公]?
Y-Yes.
Now it was my turn to go bright red.
(When he tells me I'm incredibly cute
and incredibly sweet...
right to my face like that...)
(I'm so happy I can't say a word.)
Hee hee hee.
Why are you laughing again?
I guess I'm laughing because I'm embarrassed...
And I'm happy because you always
tell me exactly how you feel, Totomaru.
R-Really?"""


LABELS = {
    "モモ":"Momo", "アンズ":"Anzu", "部長":"Captain", "園長先生":"Director",
    "金春由加":"Yuka", "金春実":"Minoru", "金春正":"Tadashi",
    "金春友子":"Tomoko", "牧田要":"Makita", "鬼ヶ島勇":"Onigashima",
    "立里恭弥":"Tatsusato", "工藤尚宏":"Kudo", "前川剛":"Maekawa",
    "菊川智也":"Kikukawa", "坂浦アラタ":"Arata", "静木ユヅル":"Yuzuru",
    "無竹優斗":"Yuto", "未良子裕太":"Yuta Mirako", "プロデューサー":"Producer",
    "カメラマン":"Cameraman", "ファン":"Fan", "女性":"Woman", "女子高生":"Schoolgirl",
    "男子高校生":"Schoolboy", "教師":"Teacher", "琴吹教師":"Kotobuki Teacher",
    "一同":"Everyone", "審判":"Referee", "不良":"Thug", "4人":"All Four", "四人":"All Four",
    "ヤンキー一同":"All the Punks", "ヤンキー達":"Punks", "女子高生一同":"Schoolgirls",
    "演出家":"Director", "校長":"Principal", "俳優":"Actor", "警察":"Police",
    "2年一同":"Second-Years", "スタッフ":"Staff", "全員":"Everyone", "二人":"Both",
    "鬼ヶ島組組員":"Onigashima", "恨島組組員":"Uramishima",
    "恨島組組員達":"Uramishima Men", "???":"???"
}


def label(key):
    import re
    import unicodedata
    display = unicodedata.normalize("NFKC",key.split("/")[-1])
    if display in LABELS:
        return LABELS[display]
    match = re.fullmatch(r"([123])年ヤンキー(\d|達)",display)
    if match:
        year = {"1":"First","2":"Second","3":"Third"}[match[1]]
        return year+"-Years" if match[2]=="達" else match[1]+("st","nd","rd")[int(match[1])-1]+" Yr Punk "+match[2]
    stem = display.rstrip("0123456789")
    return LABELS[stem]+" "+display[len(stem):]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    src = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))["rows"]
    existing = json.loads(TRANSLATION.read_text(encoding="utf8"))
    ids = {r["id"] for r in existing}
    additions = []
    for scene,english in [("kboTEXT_50ufn_01",UFN),("kboTEXT_01toto_01",TOTO)]:
        batch = [r for r in src if r["scene"]==scene and r["kind"]=="text"][80:160]
        for r,en in zip(batch,english.splitlines(),strict=True):
            check(r["id"] not in ids,"Already translated "+r["id"])
            check(r["tokens"]==(["[主人公]"] if "[主人公]" in en else []),"Token mismatch "+r["id"])
            additions.append(dict(r,en=en,stage="proofread"))
        print(scene,len(batch),batch[0]["id"],batch[-1]["id"])
    for row in src:
        if row["kind"]=="speaker" and row["id"] not in ids:
            additions.append(dict(row,en=label(row["jp"]),stage="draft"))
    print(len(additions),"additions")
    print(ascii([(r["id"],r["en"]) for r in additions[:2]+additions[-2:]]))
    if args.write:
        path = TRANSLATION.with_suffix(".tmp")
        path.write_text(json.dumps(existing+additions,indent=2,ensure_ascii=False),encoding="utf8")
        path.replace(TRANSLATION)


if __name__=="__main__":
    main()




