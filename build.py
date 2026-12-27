"""Build the AIM 2026 paper index from the official programme and IEEE metadata."""
from collections import OrderedDict
from pathlib import Path
import argparse
import html
import json
import re
import unicodedata

import requests
from bs4 import BeautifulSoup

PROGRAMME = "https://aim2026.com/technical_program.php"
VOLUME = "2026 IEEE/ASME International Conference on Advanced Intelligent Mechatronics (AIM)"
PREFIX = "10.1109/aim65483.2026."
# Revised titles checked by programme ID, subject and byline. Each DOI is used once.
VARIANTS = {
    578:11657904, 468:11658180, 116:11658195, 538:11658181, 481:11658319,
    509:11658105, 323:11658142, 412:11658254, 548:11658065, 510:11658066,
    505:11658116, 224:11657897, 596:11658060, 298:11658064, 130:11658083,
    594:11658063, 313:11658326, 404:11658163, 124:11658335, 157:11658347,
    591:11658314, 553:11658110, 382:11658081, 260:11658246, 288:11658353,
    582:11658091, 609:11658291, 165:11658119, 188:11658212, 6:11658154,
    556:11658021, 605:11658036, 185:11658248, 630:11658220, 623:11658336,
    542:11658199, 474:11657905, 558:11658225, 586:11658102, 453:11658115,
    13:11658130, 427:11658160, 444:11658299, 59:11658279, 414:11658308,
    113:11658328, 322:11658019
}


def clean(text):
    text = re.sub(r"[\x80-\x9f]", lambda m: m[0].encode("latin1").decode("cp1252"), text)
    return " ".join(html.unescape(text).split())


def key(text):
    return "".join(c for c in unicodedata.normalize("NFKD", html.unescape(text).lower()) if c.isalnum())


def build(programme, publications):
    soup = BeautifulSoup(programme, "html.parser")
    articles = {r["DOI"].lower(): r for r in publications if r.get("author") and r["DOI"].lower().startswith(PREFIX)}
    by_title = {key(r["title"][0]): doi for doi,r in articles.items()}
    works, used = OrderedDict(), set()
    groups = [c for c in soup.select(".session-card") if re.search(r"\d+ papers?", c.get_text()) and "[" in c.get("onclick","")]
    assert len(groups) == 83
    for no, card in enumerate(groups, 1):
        raw = card["onclick"]
        entries = json.loads(raw[raw.index("["):raw.rindex("]")+1])
        room = clean(card.select_one(".sess-code").text)
        session = clean(card.select_one(".sess-name").text)
        period, day = clean(card.select_one(".sess-time").text).split(" - ")
        date = "2026-07-%02d" % int(day.split()[-1])
        period = period.zfill(11)
        category = "Journal presentation" if session.startswith(("TMECH", "RA-L")) else "Conference programme"
        for item in entries:
            pid = str(item["id"])
            title = clean(item["title"])
            if pid in works:
                assert pid in {"633","636"} and works[pid]["title"] == title
                works[pid]["oral"] = f"Also in S{no:02} · {session} · Jul {day.split()[-1]} · {period} · {room}"
                continue
            paper = dict(id=pid, title=title, authors=[clean(a) for a in item["authors"].split(",") if a.strip()],
                         session=session, code=f"S{no:02}", date=date, time=period, room=room,
                         type=category, url=PROGRAMME)
            doi = by_title.get(key(item["title"]))
            if int(pid) in VARIANTS:
                revised = PREFIX + str(VARIANTS[int(pid)])
                assert not doi or doi == revised
                doi = revised
            if doi:
                assert doi not in used
                used.add(doi)
                authors = articles[doi]["author"]
                paper["authors"] = [clean(a.get("given","")+" "+a["family"]) for a in authors]
                places = list(dict.fromkeys(clean(aff["name"]) for a in authors for aff in a.get("affiliation",[]) if aff.get("name","").strip()))
                if places:
                    paper["affiliations"] = places
                paper["doi"] = doi
            if pid == "522":
                paper["authors"] = ["Sefa Furkan Küçükoğlu", "Mehmet İsmet Can Dede"]
                paper["doi"] = "10.1109/TMECH.2025.3602716"
            works[pid] = paper
    assert len(works) == len({w["title"].casefold() for w in works.values()}) == 440
    assert len(used) == len(articles) == 363
    assert sum("oral" in w for w in works.values()) == 2
    return list(works.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--programme", type=Path)
    parser.add_argument("--metadata", type=Path)
    args = parser.parse_args()
    if args.programme:
        page = args.programme.read_text("utf-8")
    else:
        response = requests.get(PROGRAMME, timeout=60)
        response.raise_for_status()
        page = response.content.decode("utf-8")
    if args.metadata:
        items = json.loads(args.metadata.read_bytes())
    else:
        response = requests.get("https://api.crossref.org/works", params={
            "filter": f"container-title:{VOLUME},prefix:10.1109,type:proceedings-article",
            "rows": 700, "select": "DOI,title,author,container-title"
        }, timeout=90)
        response.raise_for_status()
        items = response.json()["message"]["items"]
    result = build(page, items)
    Path(__file__).with_name("data.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(len(result), "works in", len({r["code"] for r in result}), "sessions")
