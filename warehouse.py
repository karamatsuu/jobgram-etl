"""Jobgram CSV arxivini o‘qish va PostgreSQL ga atomar yuklash."""
import csv
import hashlib
import io
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FILENAME = "jobgram_org_2025.zip"
REV = "bd32213bf875b608af41f6aaa50124b8cf91fc66"
URL = f"https://media.githubusercontent.com/media/thedatabek/medium/{REV}/csv/{FILENAME}"
SHA256 = "fc417e3d1fcd719647571fb5f05902bb85f1956d55f44f608d9b410137511c86"


COLUMNS = {
    "jobs": ("id", "is_job_vacancy", "message_id", "job_name", "created_at", "job_salary"),
    "job_locations": ("job_id", "country_code", "city", "is_remote_work"),
    "occupations": ("id", "job_id", "occupation"),
    "requirement_skills": ("job_id", "skill"),
    "messages": ("id", "chat_id"),
    "channels": ("chat_id", "title"),
}


def download(target: Path):
    """Git LFS orqali asl ZIP ni olish. Xato bo‘lsa yarim faylni saqlamaslik."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(URL, timeout=120) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Arxiv nazorat summasi mos kelmadi. README dagi manbani tekshiring.")
    target.write_bytes(data)


def extract(archive: Path):
    """CSV fayllarini diskka yoymasdan o‘qish. Har fayl uchun faqat kerakli ustunlar qoladi."""
    tables = {}
    csv.field_size_limit(2**22)
    with ZipFile(archive) as source:
        for name in source.namelist():
            path = Path(name)
            if path.suffix.lower() != ".csv" or path.name.startswith("._"):
                continue
            key = path.stem.lower()
            if key in tables:
                raise ValueError(f"Bir xil nomli ikkita CSV: {key}")
            with source.open(name) as stream:
                reader = csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""),
                                        strict=True)
                cols = COLUMNS.get(key, ())
                missing = set(cols) - set(reader.fieldnames or [])
                if missing:
                    raise ValueError(f"{name}: ustunlar topilmadi: {sorted(missing)}")
                if not cols:
                    # Aloqa va boshqa yordamchi fayllardan faqat qatorlar soni kerak.
                    tables[key] = range(sum(1 for _ in reader))
                    continue
                rows = []
                for record in reader:
                    if None in record or None in record.values():
                        raise ValueError(f"{name}: {reader.line_num}-qatorda ustunlar soni xato")
                    rows.append({k: record[k].strip() for k in cols})
                tables[key] = rows
    missing = COLUMNS.keys() - tables.keys()
    if missing:
        raise ValueError(f"Arxivda CSV yetishmaydi: {sorted(missing)}")
    return tables


def load(tables):
    """Barcha jadvallarni bitta tranzaksiyada almashtirish. Ulanish libpq muhitidan."""
    if not os.environ.get("PGDATABASE"):
        raise RuntimeError("Maqsadli bazani PGDATABASE orqali belgilang.")
    if not shutil.which("psql"):
        raise RuntimeError("PostgreSQL klienti (psql) PATH da topilmadi.")
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", newline="") as stream:
        stream.write("BEGIN;\n")
        stream.write((ROOT / "schema.sql").read_text(encoding="utf-8"))
        writer = csv.writer(stream, lineterminator="\n")
        for table, records in tables.items():
            if not records:
                raise ValueError(f"Jadval bo‘sh: {table}")
            stream.write(f"\nCOPY jobgram.{table} FROM STDIN WITH (FORMAT csv);\n")
            writer.writerows(records)
            stream.write("\\.\n")
        stream.write((ROOT / "verify.sql").read_text(encoding="utf-8"))
        stream.write("\nCOMMIT;\n")
        stream.seek(0)
        subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1"], check=True,
                       env={**os.environ, "PGCLIENTENCODING": "UTF8"}, stdin=stream)
