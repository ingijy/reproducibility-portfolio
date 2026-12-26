"""Offline checks for the 1804 Hangzhou account. Python 3.10+. No network."""
import argparse
import csv
import hashlib
import io
import json
import re
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = {v: i for i, v in enumerate("零一二三四五六七八九")}
UNITS = {"十": 10, "百": 100, "千": 1000}


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def number(s):
    """Parse the descending digit/unit pairs in this edition, not all Chinese."""
    check(bool(re.fullmatch(r"[一二三四五六七八九十百千]+", s)), f"numeral {s!r}")
    total, digit, previous = 0, None, 10000
    for c in s:
        if c in D:
            check(digit is None, f"adjacent digits in {s}")
            digit = D[c]
        else:
            unit = UNITS[c]
            check(unit < previous and digit is not None, f"unit order in {s}")
            total += digit * unit
            digit, previous = None, unit
    return total + (digit or 0)


def silver(s):
    major, tail = s.split("兩")
    fractions = re.fullmatch(r"(.錢)?(.分)?(.厘)?", tail)
    check(fractions, f"subunits in {s}")
    return 1000 * number(major) + sum(
        D[part[0]] * scale for part, scale in zip(fractions.groups(), [100, 10, 1]) if part
    )


def read_case(folder=ROOT):
    evidence = json.loads((folder / "evidence.json").read_text(encoding="utf-8"))
    with (folder / "ledger.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return evidence, rows


def verify(e, rows):
    width, height = e["files"][0]["pixels"]
    check((width, height) == (2490, 1301), "plate dimensions")
    ids = [f"S{i:02}" for i in range(1, 14)]
    ids.insert(3, "C03")
    check([r["id"] for r in rows] == ids + ["TS", "TC"], "entry order or duplication")
    sums, recorded = {"li": 0, "wen": 0}, {}
    for row in rows:
        code, label = row["id"], row["reading"]
        x, y, xx, yy = (int(row[k]) for k in ["x_min", "y_min", "x_max", "y_max"])
        check(0 <= x < xx <= width and 0 <= y < yy <= height, code + " locator")
        if code in ("C03", "TC"):
            check(row["kind"] == "cash" and label.endswith("千文"), code + " cash")
            unit, value = "wen", 1000 * number(label[:-2])
        else:
            check(row["kind"] == "silver", code + " silver")
            unit, value = "li", silver(label)
        check(unit == row["unit"] and value == int(row["amount"]), code + " amount/unit")
        if code.startswith("T"):
            check(row["role"] == "subtotal", "total counted twice")
            recorded[unit] = value
        else:
            check(row["role"] == "entry", "missing contribution")
            sums[unit] += value
    check(sums == recorded, "entries disagree with separate totals")
    check(sums == {"li": 4562310, "wen": 240000}, "changed totals")
    a, cash = rows[2:4]
    check(int(a["y_max"]) < int(cash["y_min"]) and
          int(a["x_min"]) < int(cash["x_max"]) <= int(a["x_max"]), "cash locator")
    xs = [int(r["x_min"]) for r in rows if r["id"] != "C03"]
    check(all(a > b for a, b in zip(xs, xs[1:])), "plate order")
    work, readings = e["works"], e["readings"]
    check(work["actual_wen_per_tael"] is None and work["metric_volume"] is None,
          "unattested conversion")
    check((work["work_year"], work["record_year"]) == (1804, 1805), "dates")
    check(work["reported_taels"] == {"operator": ">", "value": 4800}, "approximation")
    for key, pages in [("sibu", [5,6,7,7,8,8,8]), ("wul", [4,4,5,5,5,5,5]),
                       ("ncl", [618,618,619,619,619,619,619])]:
        check([r[key+"_page"] for r in readings] == pages, key + " pages")
        for i, expected in [(0,"湧金旱門"), (2,"官士商"), (3,"四千八百餘兩"), (6,"清清泠泠")]:
            check(readings[i][key] == expected, key + " reading")
        check(readings[1][key] == ("杜〔于形〕橋" if key == "sibu" else "杜子橋"), "bridge")
    check([(v["variant"], v["bridge"], v["contributors"]) for v in e["web"]["views"]]
          == [("zh","杜于橋","宫士商"), ("zh-hans","杜于桥","宫士商"),
              ("zh-hant","杜於橋","宮士商")], "web display layers")
    values = []
    for i, s in enumerate(work["sections"]):
        text = s["reading"]
        check(text.endswith("方") and number(text[:-1]) == s["fang"], "earthwork numeral")
        check(all(readings[4+i][k] == text for k in ("sibu","wul","ncl")), "earthwork evidence")
        values.append(s["fang"])
    check(values == [4794, 4651], "earthwork")
    base, wen = Fraction(sums["li"], 1000), sums["wen"]
    cutoff = wen / (work["reported_taels"]["value"] - base)
    check(cutoff == Fraction(8000000, 7923), "threshold")
    return base, wen, cutoff, sum(values)


def html_check(path, evidence, rows):
    src = path.read_text(encoding="utf-8")
    match = re.search(r'<script id="data" type="application/json">(.*?)</script>', src, re.S)
    check(match, "offline data block")
    data = json.loads(match[1])
    check(data["evidence"] == evidence, "offline evidence")
    check(list(csv.DictReader(io.StringIO(data["csv"]))) == rows, "offline ledger")


def check_web(folder, e):
    """Read only the supplied chapter HTML files, never fetch or upload them."""
    for record in e["web"]["views"]:
        variant = record["variant"]
        text = (folder / (variant + ".html")).read_text(encoding="utf-8")
        for key, value in [("wgRevisionId", e["web"]["chapter_id"]), ("wgUserVariant", variant)]:
            needle = r'"' + key + r'"\s*:\s*' + re.escape(json.dumps(value)) + r'(?=[,}])'
            check(re.search(needle, text), variant + " revision/locale changed")
        for key in ("bridge", "contributors"):
            check(text.count(record[key]) == 1, variant + " " + key + " changed")
    print("3 chapter renderings match the recorded strings and chapter revision.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plate", type=Path, help="optional unmodified reverse PNG")
    p.add_argument("--views", type=Path, help="folder holding zh.html, zh-hans.html, zh-hant.html")
    args = p.parse_args()
    e, rows = read_case()
    base, wen, cutoff, total = verify(e, rows)
    html_check(ROOT / "hangzhou-1804.html", e, rows)
    print("Silver (taels):", Decimal(base.numerator) / base.denominator, "| cash (wen):", wen)
    print("Excavation (fang):", total, "| r for exactly 4800:", cutoff)
    for r in (1000, 1009, 1010, 1200):
        value = base + Fraction(wen, r)
        print(f"Scenario {r} wen/tael: {float(value):.6f} taels, above 4800 = {value > 4800}")
    if args.plate:
        check(hashlib.sha256(args.plate.read_bytes()).hexdigest() == e["files"][0]["sha256"],
              "different plate bytes")
        print("Reverse PNG matches the registered SHA-256.")
    if args.views:
        check_web(args.views, e)
    print("PASS: internal consistency. No authentication of historical readings or exchange rates.")


if __name__ == "__main__":
    main()
