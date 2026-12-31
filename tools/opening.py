"""Seed reviewed opening scenes, replay titles and choices by source ID."""
import argparse
import json
import re
import unicodedata

from scenario import WORK, TRANSLATION, check

UFN = """It's finally here...
It sure is...
Our first summer break in high school!
Let's make it a summer to remember!
A summer to remember!
Now even you're joining in, Hikaru?
You guys are way too excited...
W-Well,
it's my first summer break
since I made friends... I'm so happy!
Oh, Hikaru...!
Forget those dark days in grade and middle school!
We're gonna have a blast together!
Yeah...!
After the ceremony that ended our first term,
I stood around with everyone
talking about our plans for the summer.
We'd already decided
that I'd get together with Totomaru and the guys
over the break.
My first summer at Shishiku
looked like it was going to be
a summer of firsts.
So... what do people normally
do for fun over summer break?!
There's tons of stuff!
Camping, barbecues,
the pool, fireworks... Even the arcade would do!
You go there after school all the time.
You wanna go over summer break too?
Yeah, but the arcade's got air conditioning,
so it's nice and cool, right?
Well, true.
Man, you guys have no sense of romance.
Ever think about taking a girl on a date
or picking up girls at the beach?
Nope. You don't have any plans like that either.
Pretty sure of yourself, huh?
Well, you're right. I don't...
Why waste a perfectly good summer
on something
that boring?
Wow. So you've already decided it's boring.
That's Konparu for you. Well, even without girls,
we can have plenty of fun on our own!
Right, Hikaru?
Y-Yeah.
(There's a girl right here, actually.
Well, I'm glad nobody figured it out
all through the first term...!)
So what should we do?
I wanna do at least one
big thing over the break.
Something big?
You know, like
going somewhere fun and staying overnight!
What?!
Overnight, huh...
Would that be tough for you, Konparu?
You've gotta look after your brothers, right?
No, Mom said
she wouldn't be that busy in August.
If we plan it around her days off, I should be fine.
Seriously?!
You're coming too, right, Hikaru?
W-Well...
(A-An overnight trip... That could be trouble.
They might find out I'm a girl...)
And Snake... Yeah, I guess he'll come.
Huh? Don't sound so thrilled.
Well, when you're around,
I get the feeling you're plotting something.
Heh. Relax.
I've turned over a new leaf, okay?
I'm done getting my hands dirty.
You'll get somebody else to do it instead.
I never said that!
Well, knowing you, Snake,
you'd say that and then—
Mmph!"""

TOTO = """(Oh, a message from Totomaru.
Is he here already?)
Okay, I'm off!
Have a lovely day, miss!
...Is Hikaru still sulking today?
He hasn't even eaten breakfast yet, has he?
Ha ha... He's a handful, all right.
But don't you worry!
I'll do everything I can to talk him around!
G-Good luck with that.
(I wonder if Hikaru's staying home again today.)
(That's gotta be rough.
But I guess this is how things were meant to be.)
(Hang in there, Hikaru...!)
To win over Totomaru's dad,
I told everyone at Shishiku who I really was.
That was a month ago.
Now we're in our second year of high school,
and since April, Hikaru's been at Shishiku Academy
while I've been going to Kotobuki Girls' School.
As my real self, Hinako Nakayama, of course.
As my real self, [主人公] Nakayama, of course.
Saying goodbye to everyone at Shishiku
was really hard.
Totomaru had always been by my side.
Now that we went to different schools,
I missed him most of all.
But then—
Hey, Hinako!
Morning!!
Hey, [主人公]!
Morning!!
Morning, Totomaru!
Even after we started going to different schools,
Totomaru and I still walked
to school together every morning.
...Hee hee.
Oh? What's up?
You're even happier than usual today.
I just feel happy, I guess.
I miss seeing everyone at Shishiku,
but...
Being able to walk with you like this
every morning makes me really happy, Totomaru.
Y-Yeah. I'm really happy too.
And when you smile like that,
you're so c... cu...
Ghh!!
?! Totomaru, what's wrong?!
Why did you just punch yourself...?!
Damn it, I can say it in my head,
but I can't get the words out!
That your smile's cute!! Damn it...
Oh... Thanks...
Huh?
Y-You said it. Just like that.
...Man, that's embarrassing.
Ha ha... Me too.
Anyway, uh... Shall we go?
I don't care if I'm late,
but I'd feel awful if I made you late.
It's still early. We're fine.
Let's take our time.
Wait—OH!!
Huh? What's wrong?!
That notebook you lent me,
I left it at home...
Oh, is that all?
Tomorrow's fine. I don't need it today.
Really? Sorry about that.
It's fine. Don't worry about it.
...Anyway, here. My hand.
Okay.
When I took Totomaru's hand,
I was surprised by how hot it was.
I stole a glance. He was red to the ears,
and I could see him struggling to play it cool.
(...Hee hee.)
I felt so happy
as I walked along beside Totomaru."""

CHOICES = """I'll ask Hikaru to help.
You'll help me, won't you, Sakaguchi-san?
Let's get the meat first.
We should bring a first-aid kit.
Let's try the drugstore.
We should think about what to wear.
I'd love to try that kick.
What martial art comes closest?
That looks like fun!
I'll chop the onions and carrots.
I'll peel the potatoes.
Don't we need to cut the meat?
I could fry an egg, at least.
That naan looks delicious!
Pick a first-year
Pick another year
Don't fight
Fight Totomaru Minowa
Fight Takayuki Konparu
Pick someone else
Start over
Fight Muneo Hebikawa
Fight First-Year Punk 1
Fight First-Year Punk 2
Fight First-Year Punk 3
Fight Rintaro Kira
Fight Yuta Mirako
Fight Houoh Onigashima
I'll show them I'm doing fine.
I'd better smooth things over.
How's your little brother, Konparu-kun?
I can't wait for the tournament!
Let's clean the griddle first.
Let's clean up around here.
I'll take out the trash.
Totomaru's Story
Konparu's Story
Next
Kira's Story
Mirako's Story
Houoh's Story
UFN Story
Battle"""

BAD = """I can't go on...
My strength drains away. I fall to my knees.
My vision blurs. I can't even move a finger.
Then I let go of the last shred of consciousness."""

NAMES = dict(斗々丸="Totomaru",金春="Konparu",吉良="Kira",未良子="Mirako",鳳凰="Houoh",
             ひかる="Hikaru",坂口="Sakaguchi",朝="AM",昼="Day",夕="Eve",夜="Night")


def replay(value):
    value = unicodedata.normalize("NFKC",value)
    value = re.sub(r"(\d+)月 *(\d+)日",r"\1/\2",value)
    for jp,en in NAMES.items():
        value = value.replace(jp,en)
    return value.replace("クリア特典","Bonus").replace("・"," & ")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    rows = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))["rows"]
    glossary = json.loads((WORK/"glossary/kenka.json").read_text(encoding="utf8"))
    speakers = {c["jp"]:c["en"] for c in glossary["characters"]}
    speakers.update(鬼ヶ島鳳凰="Houoh",鬼ヶ島ひかる="Hikaru",箕輪斗々丸="Totomaru",金春貴之="Konparu",蛇川宗男="Hebikawa",坂口春生="Sakaguchi") 
    speakers["部長/？？？"] = "???"
    choices = dict(zip(dict.fromkeys(r["jp"] for r in rows if r["kind"]=="choice"),CHOICES.splitlines(),strict=True))
    lines = {}
    for scene,english in [("kboTEXT_50ufn_01",UFN),("kboTEXT_01toto_01",TOTO),("battle_bad",BAD)]:
        batch = [r for r in rows if r["scene"]==scene and r["kind"]=="text"]
        count = len(english.splitlines())
        check(count==(4 if scene=="battle_bad" else 80),"Batch size "+scene)
        for row,en in zip(batch[:count],english.splitlines(),strict=True):
            lines[row["id"]] = en
        print(scene, count, batch[0]["id"],batch[count-1]["id"])
    result = []
    for row in rows:
        kind = row["kind"]
        en = lines.get(row["id"])
        if kind=="speaker":
            en = speakers.get(row["jp"])
        elif kind=="choice":
            en = choices[row["jp"]]
        elif kind=="replay":
            en = replay(row["jp"])
        if en:
            result.append(dict(row,en=en,stage="proofread"))
    print({k:sum(r["kind"]==k for r in result) for k in ("text","speaker","choice","replay")})
    print(ascii([(r["id"],r["en"]) for r in result[:2]+result[-3:]]))
    if args.write:
        with TRANSLATION.open("x",encoding="utf8") as out:
            json.dump(result,out,ensure_ascii=False,indent=2)


if __name__ == "__main__":
    main()



