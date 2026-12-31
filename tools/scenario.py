"""PCSG01042 Unity text inventory and verified PSARC rebuild."""
import argparse
import json
import re
from collections import Counter
from io import BytesIO

from PIL import ImageFont
from unity_assets import APP, WORK, UnityPy, archive, check, sha
from repack import RESOURCES, repack
import tables

BUILD = "0.1.57"
SOURCE = "9dbe8deb6d7f08ec9a7a24baa6bd570b4f8f478fae703a73fdefbe2f51aade03"
PATH = APP / "archive.psarc"
QA = WORK / "qa" / BUILD
TRANSLATION = WORK / "translation/en/scenario.json"
TOKEN = re.compile(r"\[[^][]+\]")
RUBY = re.compile(r"\[[^][]+'[^][]+\]")


def records(scene, script):
    speaker = voice = branch = ""
    for number, line in enumerate(script.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith(";"):
            continue
        if line.startswith(("*", "#")):
            branch = line
            continue
        kind = "text"
        value = line
        if scene.endswith("replaylist"):
            value = line.split(",")[1]
            kind = "replay"
        elif line.startswith("【"):
            speaker = line[1:line.index("】")]
            if speaker == "player":
                continue
            value = speaker
            kind = "speaker"
        elif line.startswith("[seladd "):
            value = re.search(r'text="([^"]+)"', line)[1]
            kind = "choice"
        elif line.startswith("[") and not line.startswith(("[se file=", "[主人公]")) or line.startswith("@"):
            match = re.search(r'voice="([^"]+)"', line)
            if match:
                voice = match[1]
            continue
        elif line.startswith("[") and line.endswith("]") and line!="[主人公]":
            continue
        tokens = TOKEN.findall(RUBY.sub("", value))
        yield dict(id=f"{scene}:{number}", scene=scene, line=number, kind=kind,
                   speaker=speaker, voice=voice, branch=branch, jp=value,
                   source_sha256=sha(value.encode()), tokens=tokens, ruby=RUBY.findall(value))
        if kind == "text" and (line.endswith(("」", "）")) or not line.startswith(("「", "（", "　"))):
            speaker = voice = ""


def inventory(env):
    rows, files = {}, []
    for obj in sorted((o for o in env.objects if o.type.name == "TextAsset"), key=lambda o:o.peek_name()):
        name = obj.peek_name()
        if name.endswith(".vol"):
            continue
        script = obj.read().m_Script
        active = name.startswith("kboTEXT_") or name == "battle_bad" or name.endswith("replaylist")
        entries = list(records(name, script)) if active else []
        for row in entries:
            check(row["id"] not in rows, "Duplicate record "+row["id"])
            rows[row["id"]] = row
        files.append(dict(name=name, path_id=obj.path_id, count=len(entries), sha256=sha(script.encode())))
    return rows, files


def load():
    check(sha(PATH.read_bytes()) == SOURCE, "Wrong original archive")
    data = dict(archive(PATH))[RESOURCES]
    return UnityPy.load(data), data


def player_labels(script):
    """Use the game's default-name flag and keep the original dynamic custom branch."""
    def alias(match):
        label = f"enplayer{match.start()}"
        nl = match.group(1)
        return nl.join([f'[next target=*{label}custom eval="!(f.isDefaultName)"]',
                        "【player/Hinako】",f"[next target=*{label}end]",
                        f"*{label}custom|","【player】",f"*{label}end|", ""])
    check("*enplayer" not in script,"Speaker alias collision")
    return re.sub(r"(?m)^【player】[ \u3000]*(\r?\n)",alias,script)


def apply(env, rows, entries):
    changes, expected = {}, {}
    for entry in entries:
        key = entry["id"]
        row = rows[key]
        value = entry["en"]
        check(entry["source_sha256"] == row["source_sha256"], "Stale "+key)
        check(value.strip() and not re.search(r"[\r\n\x00]", value), "Invalid "+key)
        check(TOKEN.findall(value) == row["tokens"], "Token mismatch "+key)
        if row["kind"] == "speaker":
            check(not re.search(r"[/】]", value), "Invalid speaker "+key)
            value = row["jp"].split("/")[0]+"/"+value
        elif row["kind"] == "choice":
            check('"' not in value, "Invalid choice "+key)
            # The game splits command arguments at ASCII spaces even inside quotes.
            value = value.replace(" ", "\u2002")
        elif row["kind"] == "replay":
            check("," not in value, "Invalid replay "+key)
        elif value.startswith("[主人公]"):
            # In column zero the parser treats the name token as a standalone command.
            value = "\u200b" + value
        lines = changes.setdefault(row["scene"], {})
        check(row["line"] not in lines, "Duplicate "+key)
        lines[row["line"]] = value
    for obj in env.objects:
        if obj.type.name != "TextAsset" or obj.peek_name() not in changes:
            continue
        scene = obj.peek_name()
        asset = obj.read()
        lines = asset.m_Script.splitlines(keepends=True)
        for number, value in changes[scene].items():
            original = rows[f"{scene}:{number}"]["jp"]
            line = lines[number-1]
            check(line.count(original) == 1, "Ambiguous "+scene)
            lines[number-1] = line.replace(original, value, 1)
        asset.m_Script = player_labels("".join(lines))
        expected[obj.path_id] = asset.m_Script
        asset.save()
    return expected


def verify(original, data, expected):
    before = {o.path_id:o for o in original.objects}
    after = {o.path_id:o for o in UnityPy.load(data).objects}
    check(before.keys() == after.keys(), "Object IDs changed")
    for key, obj in after.items():
        if key in expected:
            if obj.type.name=="Texture2D":
                check(obj.get_raw_data()==expected[key],"Texture mismatch")
            else:
                check(obj.read().m_Script == expected[key], "Script mismatch "+str(key))
        else:
            check(obj.get_raw_data() == before[key].get_raw_data(), "Object changed "+str(key))
    print("Verified", len(after), "objects,", len(expected), "modified scripts")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["extract","baseline","build","inspect"])
    parser.add_argument("record", nargs="?")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    env, source = load()
    rows, files = inventory(env)
    print(len(files), "assets", Counter(r["kind"] for r in rows.values()))
    if args.action == "inspect":
        print(ascii(rows[args.record]))
        return
    if args.action == "extract":
        print(ascii([r["id"] for r in list(rows.values())[:3]]))
        if args.write:
            (WORK/"source/scenario.json").write_text(json.dumps(dict(files=files, rows=list(rows.values())),ensure_ascii=False,indent=2),encoding="utf8")
        return
    entries = json.loads(TRANSLATION.with_suffix(".en.json").read_text(encoding="utf8")) if args.action == "build" else []
    if args.action == "build":
        check(len(entries)==len(rows) and {r["id"] for r in entries}==rows.keys(),"Incomplete scenario export")
    expected = apply(env, rows, entries)
    if args.action == "build":
        battle = json.loads(tables.DEST.with_suffix(".en.json").read_text(encoding="utf8"))
        index = {r["id"]:r for r in battle}
        check(len(index)==len(battle),"Duplicate battle ID")
        matched = set()
        fontdata = bytes(next(o for o in env.objects if o.type.name=="Font").read().m_FontData)
        for obj in env.objects:
            if obj.type.name != "TextAsset" or obj.peek_name() not in tables.TABLES:
                continue
            name = obj.peek_name()
            asset = obj.read()
            matched.update(r["id"] for r in tables.rows(name,asset.m_Script))
            asset.m_Script = tables.replace(name,asset.m_Script,index,fontdata)
            expected[obj.path_id] = asset.m_Script
            asset.save()
        check(matched==index.keys(),"Incomplete battle export")
        print("Battle rows",len(index))
    atlas = None
    if args.action=="build":
        import dialog
        atlas = dialog.paint(env)
        expected[11] = next(o for o in env.objects if o.path_id==11).data
        import controls
        atlas = controls.append(env,atlas,expected)
        import attack_text
        atlas = attack_text.append(env,atlas,expected)
        import signs
        atlas = signs.append(env,atlas,expected)
        import taunt_cards
        atlas = taunt_cards.append(env,atlas,expected)
    import scene_types
    data = scene_types.restore(source,env.file.save())
    verify(UnityPy.load(source), data, expected)
    print("Byte identical:", data == source, "English rows:", len(entries))
    if not entries:
        return
    font = ImageFont.truetype(BytesIO(bytes(next(o for o in env.objects if o.type.name == "Font").read().m_FontData)),24)
    widths = [(font.getlength(r["en"].replace("[主人公]","Mary-Ann Lee")),r["id"]) for r in entries if rows[r["id"]]["kind"]=="text"]
    print("i/W",font.getlength("i"),font.getlength("W"),"Longest",sorted(widths,reverse=True)[:4])
    check(max(widths)[0] <= 680, "Review long dialogue")
    import date_cards
    import options
    changes = {date_cards.MEMBER:(QA/"date.assets").read_bytes(),
               options.MEMBER:(QA/"options.assets").read_bytes()}
    import battle_ui
    source_files = dict(archive(PATH))
    changes.update(battle_ui.scene_labels(source_files))
    changes.update(battle_ui.option_spacing(source_files))
    import name_entry
    import text_limit
    changes.update(text_limit.reorder(source_files))
    changes.update(name_entry.scene(source_files))
    for n in (27,28):
        changes[battle_ui.member(n)] = (QA/f"battle-{n}.assets").read_bytes()
    blob = repack(PATH.read_bytes(), data, atlas, changes)
    print("Archive",len(blob),sha(blob))
    if args.write:
        QA.mkdir(parents=True,exist_ok=True)
        (QA/"archive.psarc").write_bytes(blob)
        restored = dict(archive(QA/"archive.psarc"))
        check(dialog.stream(QA/"archive.psarc",1035272192,len(atlas))==atlas,"Dialogue atlas readback failed")
        check(restored[RESOURCES] == data, "PSARC readback failed")
        for name, content in archive(PATH):
            if name in changes:
                check(restored[name]==changes[name],"Metadata mismatch "+name)
            elif name != RESOURCES:
                check(content == restored[name], "Unrelated asset changed "+name)


if __name__ == "__main__":
    main()





















































