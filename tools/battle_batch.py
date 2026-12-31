"""My Honey specific taunts and reactions. Preserve every score and voice ID."""
import argparse
import json
from tables import DEST, WORK, check

# Three columns of four options per pattern, in source order.
PATTERNS = """I'll show you/Show me/I never learned/First, Fuji|how to use/how to write/how to break/then a hawk|your fists!/with your head!/my computer!/then eggplant
You can't/My dog can't/I can't/What's yours|stop/sleep at/quite pull off/is mine,|me!/my place!/that look./what's mine is mine.
I'll bet/I reach/The sun is/A samurai|everything/my hand/always/even if hungry|on this fist./to the sky!/in your hands./picks his teeth.
I'll bet/I won't bet/I'll trust/The warbler sings|everything/my money/my insurance/in the capital|on this fist./on fate./to cramming./of Heian!
I'll protect/You'll have/A stick will/It's all grit!|everyone!/to protect/babysit/It's all grit!|Myself!/me!/the future!/It's all grit!
I'll score/I'll call/I'll ask/My patience|a KO/an OB/if you're OK/has finally|in one hit!/with one shot!/before we go!/run out!
I'll break/I'll fix/I'll trade/Base|you./you./you./times height|That's all./Not yet./On one condition./divided by two.
Your life/Your prayers/Inoki's/You'd better|isn't safe/are all/backup/clean up|with me./in order./needs help./after yourself!
Are you/Do you/Is the/I think,|ready/to be/food/therefore|to die?/seen?/fresh?/I am.
I'll show you/Wanna see/Show me/3.14|what real terror/your own soul/a half-baked/1592|feels like./comedy?/parent./6535...
Save your/Make your/Keep your/Load the|sleep talking/excuses/love confession/tuna onto|for bedtime./right now./to yourself./the boat.
Don't judge/I can't steer/Don't lose/Three years|by looks,/by feel./your stamp/on a stone|okay?/at all./while watching./builds patience.
Let's see/Tell me/I'd like to see/Sine|what you've got./what's trendy/tomorrow's/cosine|Show me./these days./forecast./tangent
I'll teach you/Teach me/Admit/I'm gonna|the basics/the ABCs/our views/put you in|of fighting./of cooking./differ./a joint lock!
Come at me/Stay out/Run in/A clever hawk|if you think/if you're going/when it's time/hides|you can win./to lose./to fight./its talons.
Quit acting/Don't get/Don't panic/Build a|so tough!/carried away./and freeze./good country|Got it?!/It won't last./So you can say./Kamakura rule!
You wanna/How much/I miss/Your mom's|get hurt/do you want/seeing my/navel|that bad?/to see me?/mom more./sticks out!
I'll settle/I'll kick/Do monkeys/Even Buddha|this/that bamboo/fall/gets mad|right now!/right now!/from trees?/the third time.
My heart/The roar/I can't stop/To be|is pounding/in my chest/staring at/to exist|nonstop./is too much./that chest!/to live
Tell me/I'll explain/I still don't/You idiot!|what this feeling/the justice/see the/If you can shoot,|really is./of this fight./appeal./shoot!
When you/If you/When you/Marriage is|stare like that,/get caught,/find it,/a strange|I get shy./it sticks out./it's off./and lovely thing.
Get down/Hand out/No chocolates/Hydrogen|on the ground/flyers/for Dad/helium|and crawl!/at your feet./this year./lithium
I wanna see/Your mom's/The principal's/A friend|your face/sleeping face/future/of a friend|when you cry./is rough./looks bleak./is a huge punk.
How long/What did you/Maybe we're/If there was|can you last/see in that/a good match/a hole|against me?/palm of yours?/after all./I'd crawl in.
You really/I hope/I wish I could/Life is|think you can win/I can buy/win on looks/so empty|against me?/it at the store./alone./Onin War
Wanna try/Wanna get/I'll try to/Wanna be|dying/reaching/living/turned into|just once?/the top./for real./a wax figure?
I wanna see/That tower/Your raised/Good fortune|your scared/is so/hand is/comes to|face./tall./tiny./a smiling home."""

REACTIONS = {
    "toto": {0:"You can't beat my fire!|Ah-tah!",1:"I'm wide awake now!|Thanks!",
             4:"Hwa-tah!|I can't see|how I'd lose!",5:"Heh, did you eat|something bad?",
             6:"You think that'll|scare me?",8:"Yah... Uh...|What's your point?",
             9:"No kung fu movie|has a line like that!",19:"My kung fu's|just as good!"},
    "kon": {0:"Heh. Big talk.",1:"Hah!|I owe you for this.",
            4:"Ah-choo!|I'm disappointed.",5:"That's enough|fooling around.",
            8:"Ah-tah... Huh?",9:"Is the nightmare back?",19:"I'll answer you|with kung fu too...!"},
    "kira": {0:"Damn...|What am I doing?",1:"Your intensity|woke me up.",
             4:"Ah-tah!|You think that'll win?|Ridiculous.",5:"Heh...|What are you saying?",
             8:"Hwah!|...What was that?",9:"!|Is my headache making me hear things?",
             19:"Kung fu has no use|for those words...!"},
    "mira": {0:"Can I expect|a good fight?|Ah-tah!",1:"So you woke me up.|Is that it?",
             4:"Heh!|Try a little harder!",5:"Ugh,|I'm so over this.",
             8:"Hwah...|Wow, that's a bad joke.",9:"Sorry,|did I hear you right?",
             10:"A surprise attack?|I'm actually bad with those.",19:"Scared of|my kung fu?"},
    "houo": {0:"You're a worthy|opponent.",1:"Heh...|That's some spirit.",
             4:"Foolish words and deeds.",5:"Is this really the time|to fool around?",
             8:"Your nonsense won't break me.",9:"Hm?|What a strange dream.",
             19:"You'd block my path|to conquest?"}
}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    source = json.loads((WORK/"source/battle.json").read_text(encoding="utf8"))
    entries = {r["id"]:r for r in json.loads(DEST.read_text(encoding="utf8"))}
    english = {"tanka:4:18:0:1":"This one?"}
    for i,line in enumerate(PATTERNS.splitlines()):
        for c,column in enumerate(line.split("|")):
            options = column.split("/")
            check(len(options)==4,"Wrong column "+str(i))
            for j,value in enumerate(options):
                english[f"tanka:{i//3}:{i%3}:{c}:{j}"] = value
    for group,items in REACTIONS.items():
        for index,value in items.items():
            english[f"reaction:{group}:{index}"] = value.replace("|","\n")
    for row in source:
        key = row["id"]
        if key in english:
            value = english[key]
            check(value.count("\n")==row["jp"].count("\n"),"Line count "+key)
            entries[key] = dict(row,en=value,stage="draft")
    check(len(entries)==len(source),"Missing entries")
    print(len(entries),"rows",[(k,english[k]) for k in list(english)[:4]])
    if args.write:
        dest = DEST.with_suffix(".tmp")
        dest.write_text(json.dumps([entries[r["id"]] for r in source],ensure_ascii=False,indent=2),encoding="utf8")
        dest.replace(DEST)


if __name__=="__main__":
    main()
