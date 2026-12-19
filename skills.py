"""Turn Jobgram requirement text into distinct, comparable skill labels."""
import re
import unicodedata

_SEPARATORS = re.compile(r"[,;|\r\n•●▪‣]+")
_APOSTROPHES = str.maketrans({c: "'" for c in "æʻʼ‘’`´ʹ"})
_SKIP = {
    "n/a", "na", "none", "null", "not specified", "unknown", "unspecified",
    "no skills required", "not required", "belgilanmagan", "yo'q", "talab etilmaydi",
    "and", "or", "va", "yoki", "etc", "v.b", "erkak", "ayol", "yosh", "yigit", "qiz",
    "male", "female", "male/female", "female/male", "other relevant languages",
    "similar languages", "similar programming languages", "related field",
}
_NOT_SKILL = re.compile(
    r"\byosh(?:i|dan|ga|da|gacha|dagi|lar)?\b|"
    r"\b(?:age[sd]?|years old|gender|jinsi|ish vaqti|ish tartibi)\b|"
    r"talab (?:qilinmaydi|etilmaydi)|\bno experience required\b"
)
_ALIASES = {
    "js": "javascript", "ts": "typescript", "html5": "html", "css3": "css",
    "reactjs": "react", "vuejs": "vue", "angularjs": "angular",
    "nodejs": "node.js", "nextjs": "next.js", "nuxtjs": "nuxt",
    "nestjs": "nest.js", "expressjs": "express.js", "tailwindcss": "tailwind",
    "postgres": "postgresql", "golang": "go", "restful api": "rest api",
    "restful apis": "rest api", "rest apis": "rest api",
    "ms excel": "excel", "microsoft excel": "excel",
    "problem solving skills": "problem-solving", "problem-solving skills": "problem-solving",
    "communication skills": "communication", "ability to work in a team": "teamwork",
    "xushmuomila": "xushmuomala", "hushmuomala": "xushmuomala", "hushmuomila": "xushmuomala",
    "mas'ulyatli": "mas'uliyatli", "ma'suliyatli": "mas'uliyatli",
}
# Recognize named technologies inside sentences, even where other words became
# question marks in the source. Match JS framework names before standalone JS.
_TECH = re.compile(
    r"(?<!\w)(?:(?:react|vue|node|next|nuxt|nest|express|angular)\s*\.?\s*js|"
    r"tailwind\s*css|java\s*script|type\s*script|react(?! to\b)|angular|vue|vuex|nuxt|"
    r"html5?|css3?|jquery|sass|bootstrap|redux|tailwind|python|java|js|c\+\+|c#|"
    r"asp\.\s*net|\.net|django|flask|php|laravel|spring boot|spring framework|"
    r"golang|kotlin|flutter|dart|postgres(?:ql)?|mysql|nosql|sql|mongodb|redis|"
    r"docker|kubernetes|git|github|gitlab|ci/cd|linux|aws|rest(?:ful)? apis?)(?!\w)"
)


def split_skills(value: str) -> set[str]:
    """Prefer explicit technology names, otherwise keep the cleaned requirement."""
    text = unicodedata.normalize("NFKC", value or "").casefold().translate(_APOSTROPHES)
    text = re.sub(r"\b([og])\?(?=[a-z])", r"\1'", text)
    labels = set()
    for part in _SEPARATORS.split(text):
        part = " ".join(part.split()).strip(" \t-–—*:[]\"").rstrip(".")
        part = re.sub(r"^(?:and|or|va|yoki) +", "", part)
        if part.count("(") != part.count(")"):
            part = part.strip(" ()")
        elif part.startswith("(") and part.endswith(")"):
            part = part[1:-1].strip()
        part = part.rstrip(".")
        if not any(c.isalpha() for c in part) or part in _SKIP or _NOT_SKILL.search(part):
            continue
        names = _TECH.findall(part)
        if names:
            for name in names:
                if name.endswith("js") or "script" in name or name.startswith("tailwind"):
                    name = re.sub(r"[. ]", "", name)
                name = name.replace("asp. net", "asp.net")
                labels.add(_ALIASES.get(name, name))
        elif "?" not in part and not part.endswith("(e.g"):
            if part.endswith(("communication skills", "problem-solving skills")):
                part = re.sub(r"^(?:strong|excellent|good) ", "", part)
            labels.add(_ALIASES.get(part, part))
    return labels
