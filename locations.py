"""Faqat bitta hudud aniq ko‘rsatilgan shaharlarni guruhlash."""
import re
import unicodedata

ALIASES = {
    "Toshkent shahri": (
        "toshkent", "tashkent", "toshket", "toshkent sh", "tashkent city", "chilonzor",
        "yunusobod", "mirobod", "yakkasaroy", "olmazor", "uchtepa", "sergeli", "yashnobod",
        "yashnaobod", "shayxontohur", "mirzo ulugbek", "yangihayot", "bektemir", "qoraqamish",
        "toshkent yakkasaroy", "chorsu", "novza", "yangi sergili",
    ),
    "Toshkent viloyati": (
        "toshkent viloyati", "toshkent viloyat", "toshkent vil", "toshkent tumani",
        "tashkent region", "zangiota", "zangota", "chirchiq", "angren", "nurafshon", "yangiyol",
        "yangiyul", "qibray", "keles", "nazarbek", "olmaliq", "ohangaron", "yuqori chirchiq",
        "toshkent yuqori chirchiq", "bekobod", "gazalkent", "bostonliq", "toshkent nazarbek",
        "toshkent zangiota", "toshkent viloyati zangiota", "toshkent qibray", "parkent",
    ),
    "Andijon": ("andijon", "andijan", "shahrixon", "asaka", "xonobod", "marhamat"),
    "Buxoro": ("buxoro", "bukhara", "gijduvon", "kogon", "jondor", "buxoro vil jondor"),
    "Farg‘ona": ("fargona", "farona", "fergana", "qoqon", "kokand", "margilon", "margilan",
                "oltiariq", "fargona qoqon", "fargona tumani mindonobod", "quva"),
    "Jizzax": ("jizzax", "jizzakh", "zomin", "gallaorol"),
    "Namangan": ("namangan", "chust", "pop", "chortoq", "uchqorgon"),
    "Navoiy": ("navoiy", "navoi", "zarafshon", "karmana", "uchquduq"),
    "Qashqadaryo": ("qashqadaryo", "qarshi", "karshi", "shahrisabz", "shaxrisabz", "kitob",
                   "koson", "chiroqchi", "muborak"),
    "Qoraqalpog‘iston": ("qoraqalpogiston", "karakalpakstan", "nukus", "beruniy", "qongirot"),
    "Samarqand": ("samarqand", "samarkand", "urgut", "kattaqorgon", "samarqand urgut"),
    "Sirdaryo": ("sirdaryo", "syrdarya", "guliston", "yangiyer", "shirin"),
    "Surxondaryo": ("surxondaryo", "termiz", "termez", "denov", "bandixon", "angor", "sherobod"),
    "Xorazm": ("xorazm", "khorezm", "urganch", "urgench", "xiva", "khiva", "qoshkopir", "shovot",
               "yangiarik", "xonqa", "bogot", "hazarasp", "hazorasp", "urganch (dorital)", "xorazm qoshkopir"),
}
LOOKUP = {alias: name for name, aliases in ALIASES.items() for alias in aliases}
OTHER = ("Noma’lum", "Masofaviy", "Boshqa mamlakat", "Hudud aniqlanmagan")


def region(row):
    if row["is_remote_work"] == "1":
        return OTHER[1]
    code = row["country_code"].upper()
    if code != "UZ":
        return OTHER[2] if re.fullmatch("[A-Z]{2}", code) else OTHER[0]
    city = unicodedata.normalize("NFKC", row["city"]).casefold()
    city = " ".join(re.sub(r"['?æʻʼ‘’`]", "", city).split()).strip(". ")
    # "Toshkent tumani" poytaxtga kirmaydi. Avval to‘liq nom tekshiriladi.
    if city in LOOKUP:
        return LOOKUP[city]
    city = re.sub(r" (?:sha[hx]ri|sha[hx]ar|tumani|viloyati|viloyat|vil|region)$", "", city)
    return LOOKUP.get(city, OTHER[3])


def make_locations(rows):
    names = [*OTHER, *ALIASES]
    ids = {name: i for i, name in enumerate(names)}
    dim = [(i, name, "other" if name in OTHER else
            "capital" if name == "Toshkent shahri" else "region") for name, i in ids.items()]
    mapping = {int(x["job_id"]): ids[region(x)] for x in rows}
    if len(mapping) != len(rows):
        raise ValueError("job_locations.csv da bitta ish uchun bir nechta manzil satri bor.")
    return dim, mapping
