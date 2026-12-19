"""Monthly salaries in whole UZS. Leave unsupported offers for imputation."""
from decimal import Decimal, ROUND_HALF_UP
import re
import unicodedata


# Strip spelling variations only after case folding. Some CSVs encode apostrophes
# as æ and dashes as û or ù. Two different currencies imply an ambiguous offer.
_CURRENCIES = {
    "USD": r"\$|usd|doll?[ao]r|доллар",
    "RUB": r"₽|(?<![a-z])rub|руб|(?<![a-zа-я])[pр](?![a-zа-я])",
    "EUR": r"€|eur|y?evro|евро",
    "UZS": r"uzs|so['?]?m|s[≥≤]m|(?<![a-z])sum|с[ўу]м",
}
_OTHER_PERIOD = re.compile(
    r"kunlik|kuni\b|kuniga|kunda|kunbay|soat|hafta|smena|dona|ish\s*bay|"
    r"hour|daily|weekly|per\s+(?:day|week|shift|piece|video|lesson)|"
    r"/\s*(?:h|hr|day|week|kun|shift)\b|в\s+(?:день|час|неделю)|сутки"
)
_YEAR = re.compile(r"annua|per year|yearly|/year|yillik|yiliga|в год")
# The grouping separator may be a space, a dot, or a comma. A decimal
# fraction has one or two digits before a multiplier (e.g., 2,5 mln).
_NUMBER = re.compile(
    r"(?P<amount>\d+(?:[., ]\d{3})*(?:[.,]\d{1,2})?)"
    r"\s*(?P<unit>mln|mill?[iy]on|млн|m\b|ming|thousand|тыс|k\b)?"
)
_RANGE = re.compile(r"[-~]|dan|gacha|\b(?:to|and|till|до)\b|\.\.")


def _amount(token, shared_unit):
    raw = re.sub(r"[., ](?=\d{3}(?:\D|$))", "", token["amount"])
    amount = Decimal(raw.replace(",", "."))
    unit = token["unit"] or shared_unit
    # Some entries repeat a magnitude after the complete number: 3 000 000 mln.
    if unit and amount < 1000:
        amount *= 1000 if unit in {"ming", "thousand", "тыс", "k"} else 1_000_000
    elif unit and amount < 100_000:
        return Decimal(0)  # 3500 mln: don't silently interpret as UZS 3.5m.
    return amount


def parse_salary(value: str, rates: dict[str, Decimal]) -> tuple[int | None, str]:
    """Return (monthly_uzs, reason). No inferred rate or guessed currency."""
    text = " ".join(unicodedata.normalize("NFKC", value or "").casefold().split())
    text = re.sub("[æ‘’ʻʼ`]", "'", re.sub("[–—−ûù]", "-", text))
    if text in {"", "-", "n/a", "null", "none", "not specified", "belgilanmagan"}:
        return None, "empty"
    if not re.search(r"\d", text):
        if re.search(r"kelish|su[hx]bat|negoti|discuss|договор|келиш", text):
            return None, "negotiable"
        return None, "ambiguous"

    # Prefer a separately quoted monthly rate over the accompanying daily rate.
    for part in text.split("|"):
        if re.search("oylik|monthly|oyiga", part) and re.search(r"\d", part):
            text = part
            break
    text = re.split(r"\+|bonus|kpi|commission", text, maxsplit=1)[0]
    if re.search(r"moliyaviy yordam|pension|financial aid", text):
        return None, "ambiguous"
    if _OTHER_PERIOD.search(text):
        return None, "nonmonthly"
    if re.search(r"ç|₸|tenge|kzt|£|gbp|¥|aed|₺|\btry\b", text):
        return None, "ambiguous"
    currencies = [key for key, pattern in _CURRENCIES.items() if re.search(pattern, text)]
    if len(currencies) > 1:
        return None, "ambiguous"
    currency = currencies[0] if currencies else "UZS"
    # Exclude sales percentages and time references (e.g. a training month).
    text = re.sub(r"\d+(?:[.,]\d+)?\s*(?:%|foiz)", "", text)
    text = re.sub(r"\b\d{1,2}\s*-?\s*oy(?:dan|da)?\b", "", text)
    tokens = list(_NUMBER.finditer(text))
    if not 1 <= len(tokens) <= 2 or re.match(r"^\s*-\s*\d", text):
        return None, "ambiguous"

    scale = rates[currency] / (12 if _YEAR.search(text) else 1)
    unit = tokens[-1]["unit"] or tokens[0]["unit"]
    amounts = [_amount(token, unit) for token in tokens]
    if len(tokens) == 2:
        first, second = tokens
        between = text[first.end():second.start()]
        if not between.strip() and first["unit"] in {"mln", "million", "m"} and second["unit"] == "ming":
            amounts = [sum(amounts)]  # 1 mln 200 ming
        elif not _RANGE.search(between) or amounts[0] > amounts[1]:
            return None, "ambiguous"
    if not all(500_000 <= n * scale <= 200_000_000 for n in amounts):
        return None, "outlier"
    monthly = sum(amounts) * scale / len(amounts)
    return int(monthly.to_integral_value(rounding=ROUND_HALF_UP)), "reported"
