"""Check speaker labels against the source inventory and the established cast."""
import argparse
from collections import Counter
import json
import re
import unicodedata
from title import WORK, check

WORKING = WORK / "translation/en/scenario.json"
NAMES = {
    "鬼ヶ島勇":"Onigashima", "モモ":"Momo", "アンズ":"Anzu",
    "金春由加":"Yuka", "金春実":"Minoru", "金春正":"Tadashi", "金春友子":"Tomoko",
    "牧田要":"Makita", "立里恭弥":"Tatesato", "坂浦アラタ":"Arata",
    "静木ユヅル":"Yuzuru", "無竹優斗":"Yuto", "工藤尚宏":"Kudo",
    "前川剛":"Maekawa","菊川智也":"Kikukawa","未良子裕太":"Yuta Mirako",
    "部長":"Captain","園長先生":"Director","プロデューサー":"Producer",
    "カメラマン":"Cameraman","教師":"Teacher","琴吹教師":"Kotobuki Teacher",
    "一同":"Everyone","全員":"Everyone","二人":"Both","四人":"All Four","4人":"All Four",
    "審判":"Referee","校長":"Principal","演出家":"Director","俳優":"Actor",
    "女性":"Woman","警察":"Police","スタッフ":"Staff","女子高生一同":"Schoolgirls",
    "ヤンキー一同":"All the Punks","ヤンキー達":"Punks","2年一同":"Second-Years",
    "1年ヤンキー達":"First-Years","2年ヤンキー達":"Second-Years",
    "恨島組組員達":"Uramishima Men","???":"???"
}
GROUPS = {"ファン":"Fan","女性":"Woman","女子高生":"Schoolgirl","男子高校生":"Schoolboy",
          "不良":"Thug","鬼ヶ島組組員":"Onigashima","恨島組組員":"Uramishima",
          "1年ヤンキー":"1st Yr Punk","2年ヤンキー":"2nd Yr Punk","3年ヤンキー":"3rd Yr Punk"}


def display(source):
    label = unicodedata.normalize("NFKC",source.split("/")[-1])
    if label in NAMES:
        return NAMES[label]
    match = re.fullmatch(r"(.+?)([0-9]+)",label)
    check(match and match[1] in GROUPS,"Unknown speaker "+ascii(source))
    return GROUPS[match[1]]+" "+match[2]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    records = json.loads(WORKING.read_text(encoding="utf8"))
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))["rows"]
    speakers = {r["id"]:r for r in source if r["kind"]=="speaker"}
    changed = {}
    review = Counter()
    for r in records:
        if r["kind"]!="speaker":
            continue
        original = speakers.pop(r["id"])
        check(r["source_sha256"]==original["source_sha256"],"Stale speaker")
        if r["stage"]!="draft":
            continue
        expected = display(r["jp"])
        if r["en"]!=expected:
            changed[r["id"]] = [r["en"],expected]
            r["en"] = expected
        review[expected] += 1
        r["stage"] = "proofread"
    check(not speakers,"Missing speaker labels")
    print("Reviewed",sum(review.values()),"labels",review.most_common(6))
    print("Changes",len(changed),list(changed.items())[:3])
    if args.write:
        (WORK/"qa/speaker-edits.json").write_text(json.dumps(changed,indent=2),encoding="utf8")
        tmp = WORKING.with_suffix(".tmp")
        tmp.write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding="utf8")
        tmp.replace(WORKING)


if __name__=="__main__":
    main()
