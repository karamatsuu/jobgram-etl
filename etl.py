"""Jobgram ETL. python3 etl.py [path/to/jobgram_org_2025.zip] [--check-only]"""
import argparse
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from locations import make_locations
from salary import parse_salary
from skills import split_skills
from warehouse import FILENAME, download, extract, load

# https://cbu.uz/uz/arkhiv-kursov-valyut/json/all/2025-01-01/ (Date = 27.12.2024)
RATES = {"UZS": Decimal("1"), "USD": Decimal("12920.48"),
         "RUB": Decimal("130.17"), "EUR": Decimal("13436.01")}
UNKNOWN = "Noma’lum"
SOFTWARE = re.compile(
    r"\b(?:software|dasturchi\w*|programmer|programming|(?<!business )developer\w*|"
    r"front[ -]?end|back[ -]?end|full[ -]?stack|devops|qa engineer|"
    r"(?:web|mobile|java|python|php) development)\b", re.I,
)


def iso_date(value):
    try:
        return datetime.fromisoformat(value.strip()).date().isoformat()
    except ValueError:
        for pattern in ("%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(value.strip(), pattern).date().isoformat()
            except ValueError:
                continue
        raise ValueError(f"Noto‘g‘ri sana: {value!r}") from None


OCC_ALIASES = {
    "sales manager": "sotuv menejeri", "sotuv menejer": "sotuv menejeri",
    "sotuv menedjeri": "sotuv menejeri", "salesperson": "sotuvchi",
    "cashier": "kassir", "driver": "haydovchi", "courier": "kuryer",
    "cook": "oshpaz", "waiter": "ofitsiant", "ofitsant": "ofitsiant",
    "ofitsantka": "ofitsiant", "accountant": "buxgalter", "cleaner": "farrosh",
    "sales representative": "savdo vakili", "call centre operator": "call center operator",
    "call center operatori": "call center operator", "call markaz operatori": "call center operator",
    "programmer": "dasturchi", "welder": "payvandchi", "advertising manager": "reklama menejeri",
    "warehouse worker": "ombor ishchisi", "production worker": "ishlab chiqarish ishchisi",
}


def occupation(value):
    name = unicodedata.normalize("NFKC", value).casefold()
    name = re.sub(r"[’‘ʻʼ`æ]|(?<=[og])\?(?=[a-z])", "'", name)
    name = " ".join(re.sub(r"\?+", " ", name).split()).strip(" .,-/()")
    name = re.sub(r"\b(front|back)[ -]end\b", r"\1end", name)
    if name in {"n/a", "none", "null", "unknown", "not specified"} or not re.search(r"[^\W\d_]", name):
        return ""
    return OCC_ALIASES.get(name, name) if len(name) > 1 else ""


def mean(values):
    return int((Decimal(sum(values)) / len(values)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def impute(offers, primary, links):
    """Bir ish o‘rni har bir tegishli kasbning o‘rtachasiga ko‘pi bilan bir marta kiradi."""
    observed, other_ids = defaultdict(list), defaultdict(list)
    all_values = [amount for amount, _ in offers.values() if amount is not None]
    if not all_values:
        raise ValueError("Hisoblash uchun yaroqli birorta maosh topilmadi.")
    for job, oid in links:
        if oid == 0:
            continue
        other_ids[job].append(oid)
        if offers[job][0] is not None:
            observed[oid].append(offers[job][0])
    means = {oid: mean(values) for oid, values in observed.items()}
    overall = mean(all_values)
    result = {}
    for job, (amount, reason) in offers.items():
        if amount is not None:
            result[job] = (None, amount, "reported", reason)
            continue
        oid = primary[job]
        if oid not in means:
            # Qo‘shimcha kasblardan maoshi ko‘rsatilgan e’lonlari eng ko‘p bo‘lganini olish.
            eligible = [k for k in other_ids[job] if k in means]
            oid = min(eligible, key=lambda k: (-len(observed[k]), k), default=None)
        if oid is not None:
            result[job] = (oid, means[oid], "occupation", reason)
        else:
            result[job] = (None, overall, "global", reason)
    return result


def make_skills(rows, jobs):
    pairs = set()
    for row in rows:
        job = int(row["job_id"])
        if job in jobs:
            pairs.update((job, skill) for skill in split_skills(row["skill"]))
    ids = {s: i for i, s in enumerate(sorted({s for _, s in pairs}), 1)}
    return [(i, s) for s, i in ids.items()], sorted((j, ids[s]) for j, s in pairs)


def make_occupations(rows, jobs):
    names = defaultdict(list)
    for row in sorted(rows, key=lambda r: int(r["id"])):
        job, name = int(row["job_id"]), occupation(row["occupation"])
        if job in jobs and name and name not in names[job]:
            names[job].append(name)
    for job, row in jobs.items():
        if not names[job]:
            names[job].append(occupation(row["job_name"]) or UNKNOWN)
    unique = sorted({s for group in names.values() for s in group} - {UNKNOWN})
    ids = {s: i for i, s in enumerate([UNKNOWN] + unique)}
    primary = {j: ids[group[0]] for j, group in names.items()}
    links = sorted((j, ids[s]) for j, group in names.items() for s in group)
    it = {j for j, group in names.items()
          if any(SOFTWARE.search(s) for s in [jobs[j]["job_name"], *group])}
    return [(i, s) for s, i in ids.items()], primary, links, it


def make_channels(channels, messages, jobs):
    # chat_id Telegram kanalini bildiradi. title maydonida kanal manzili turibdi.
    known = {int(x["chat_id"]): x["title"] for x in channels}
    by_message = {int(x["id"]): int(x["chat_id"]) for x in messages}
    if len(known) != len(channels) or len(by_message) != len(messages):
        raise ValueError("Kanal yoki xabar kaliti takrorlangan.")
    missing = sorted(set(by_message.values()) - known.keys())
    known.update({key: f"Ro‘yxatsiz kanal {i}" for i, key in enumerate(missing, 1)})
    known[0] = UNKNOWN
    mapping = {j: by_message.get(int(row["message_id"]), 0) for j, row in jobs.items()}
    return sorted(known.items()), mapping


def transform(tables):
    source = tables["jobs"]
    if len({int(row["id"]) for row in source}) != len(source):
        raise ValueError("jobs.id takrorlangan.")
    jobs = {int(r["id"]): r for r in source if r["is_job_vacancy"] == "1"}
    locations, loc_id = make_locations(tables["job_locations"])
    channels, chan_id = make_channels(tables["channels"], tables["messages"], jobs)
    occupations, primary, occ_links, it = make_occupations(tables["occupations"], jobs)
    skills, skill_links = make_skills(tables["requirement_skills"], jobs)
    offers = {j: parse_salary(row["job_salary"], RATES) for j, row in jobs.items()}
    salaries = impute(offers, primary, occ_links)
    domestic = {int(row["job_id"]) for row in tables["job_locations"]
                if row["country_code"].upper() == "UZ"}
    facts = []
    for job, row in sorted(jobs.items()):
        title = " ".join(row["job_name"].split()) or UNKNOWN
        facts.append((job, loc_id.get(job, 0), primary[job], chan_id[job],
                      iso_date(row["created_at"]), title, job in it, job in domestic, *salaries[job]))
    return {"dim_locations": locations, "dim_occupations": occupations, "dim_skills": skills,
            "dim_channels": channels, "fact_jobs": facts, "bridge_job_skills": skill_links,
            "bridge_job_occupations": occ_links}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, help="Mahalliy ZIP fayl")
    parser.add_argument("--check-only", action="store_true", help="Bazaga yozmasdan tekshirish")
    args = parser.parse_args()
    archive = args.archive or Path(FILENAME)
    if args.archive is None and not archive.exists():
        download(archive)
    source = extract(archive)
    print("CSV:", {k: len(v) for k, v in source.items()})
    tables = transform(source)
    print("Ombor:", {k: len(v) for k, v in tables.items()})
    facts = tables["fact_jobs"]
    print("Vakansiya bo‘lmagan qatorlar:", len(source["jobs"]) - len(facts))
    print("Maosh holati:", dict(Counter(row[-1] for row in facts)))
    print("Maosh manbasi:", dict(Counter(row[-2] for row in facts)))
    print("To‘ldirilgan maoshlar:", sum(row[-2] != "reported" for row in facts))
    print("Davr:", min(r[4] for r in facts), max(r[4] for r in facts))
    if not args.check_only:
        load(tables)
        print("PostgreSQL yuklash va tekshiruvlar yakunlandi.")


if __name__ == "__main__":
    main()
