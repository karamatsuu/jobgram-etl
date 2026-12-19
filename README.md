# Jobgram vakansiyalari · Python va PostgreSQL

**22 616 vakansiya** · 2024-yil 21-sentabr – 1-dekabr · maoshlar oyiga so‘mda

[1-topshiriq — ETL](etl.py) · [Sxema](schema.sql) · [2-topshiriq — SQL](analysis.sql) · [Natijalar va xulosalar](RESULTS.md) · [Tekshiruvlar](verify.sql)

Manba [Jobgram ZIP](https://github.com/thedatabek/medium/blob/bd32213bf875b608af41f6aaa50124b8cf91fc66/csv/jobgram_org_2025.zip) arxividagi 11 ta CSV fayldan iborat. Fayl nomida 2025 yozilgan, lekin vakansiyalarning haqiqiy sanalari 2024-yilga tegishli. Kuzatuv birligi — bitta `jobs.id`. Turli ID bilan qayta berilgan e’lonlar alohida hisoblanadi.

## Ishga tushirish

Python 3.10+, PostgreSQL 14+ serveri, `psql` va `createdb` klientlari kerak. Python standart kutubxonasi yetarli. Mahalliy PostgreSQL serveri ishlab turganda va joriy foydalanuvchida baza yaratish huquqi bo‘lganda quyidagilarni bajaring.

```bash
git clone https://github.com/karamatsuu/jobgram-etl.git
cd jobgram-etl
python3 -m pip install -r requirements.txt
python3 -m unittest -v

createdb jobgram_dw
export PGDATABASE=jobgram_dw
python3 etl.py
psql -X -v ON_ERROR_STOP=1 -f analysis.sql
```

`createdb` faqat birinchi safar kerak. Mavjud alohida bazada uning nomini `PGDATABASE` ga yozing. Zarur bo‘lsa `PGHOST`, `PGPORT`, `PGUSER` va `~/.pgpass` orqali ulaning. Parol repozitoriyda saqlanmaydi. PowerShell’da muhit o‘zgaruvchisi `$env:PGDATABASE = "jobgram_dw"` bilan belgilanadi.

Birinchi ishga tushirishda [warehouse.py](warehouse.py) arxivning muayyan versiyasini olib, SHA-256 nazorat summasini tekshiradi. Keyingi safar shu ZIP qayta ishlatiladi. Internet cheklangan bo‘lsa, manbadan **Download raw file** orqali olingan ZIP yo‘lini ko‘rsating.

```bash
python3 etl.py /path/to/jobgram_org_2025.zip --check-only
python3 etl.py /path/to/jobgram_org_2025.zip
psql -X -v ON_ERROR_STOP=1 -f verify.sql
```

`--check-only` CSV va o‘zgartirishlarni bazaga yozmasdan tekshiradi. Oddiy rejimda **jobgram sxemasidagi quyidagi yetti jadval to‘liq yangilanadi**. `TRUNCATE`, `COPY` va tekshiruvlar bitta tranzaksiyada bajariladi. Xato bo‘lsa o‘zgarishlar bekor bo‘ladi. Bir xil kirish fayli bir xil kalitlar va qatorlarni beradi.

## 1-topshiriq · Ma’lumotlar ombori

| Jadval | Qator | Kalit va mazmun |
|---|---:|---|
| `fact_jobs` | 22 616 | PK `job_id`. Sana, lavozim, oylik maosh, qiymat manbasi va hudud, kasb, kanal uchun FK |
| `dim_locations` | 18 | PK `location_id`. Poytaxt, 13 hudud va 4 alohida toifa |
| `dim_occupations` | 7 081 | PK `occupation_id`. Birxillashtirilgan kasb nomi |
| `dim_skills` | 15 670 | PK `skill_id`. Noyob ko‘nikma nomi |
| `dim_channels` | 26 | PK `channel_id`. Telegram kanali yoki noma’lum manba |
| `bridge_job_skills` | 36 010 | PK `(job_id, skill_id)`. Ikkala ustun ham FK |
| `bridge_job_occupations` | 31 746 | PK `(job_id, occupation_id)`. Asosiy va qo‘shimcha kasblar uchun FK |

```mermaid
erDiagram
    dim_locations ||--o{ fact_jobs : hudud
    dim_occupations ||--o{ fact_jobs : asosiy_kasb
    dim_channels ||--o{ fact_jobs : kanal
    fact_jobs ||--o{ bridge_job_skills : talab
    dim_skills ||--o{ bridge_job_skills : konikma
    fact_jobs ||--|{ bridge_job_occupations : kasblar
    dim_occupations ||--o{ bridge_job_occupations : kasb
```

### Manbalar va tozalash

- **Vakansiyalar.** `jobs.csv` dagi 22 849 qatordan `is_job_vacancy = 0` bo‘lgan 233 qator chiqarildi. `created_at` kalendar bo‘yicha tekshiriladi va `YYYY-MM-DD` shaklida PostgreSQL `DATE` ustuniga beriladi. Noto‘g‘ri sana yuklashni to‘xtatadi.
- **Kasblar.** `occupations.job_id → jobs.id`. Eng kichik `occupations.id` ga ega o‘qiladigan nom asosiy kasb bo‘ladi. Bunday nom bo‘lmasa, `job_name`, so‘ng `Noma’lum` ishlatiladi. Masalan, `Sales Manager` va `Sotuv menejeri` birlashtiriladi. Ko‘prik qolgan kasblarni saqlaydi.
- **Ko‘nikmalar.** `requirement_skills.csv` dagi 50 288 qator [skills.py](skills.py) orqali ajratiladi. Vergul, nuqtali vergul, tik chiziq, satr tashlash va ro‘yxat belgilari ajratgichdir. Registr, bo‘sh joy va apostroflar tenglashtiriladi. `JS` va `JavaScript` birlashadi, `C++`, `C#` va `.NET` saqlanadi. Bir ishdagi takrorlar bitta juftlikka aylanadi. 13 388 vakansiyada kamida bitta yaroqli talab bor. Erkin matnda barcha sinonimlarni ajratish imkoni cheklangan.
- **Manzillar.** `job_locations.job_id → jobs.id`. [locations.py](locations.py) shahar va tumanlarni hududga bog‘laydi. Masalan, Urganch Xorazmga, Toshkent tumani Toshkent viloyatiga kiradi. Masofaviy, xorijiy va hududi noaniq yozuvlar alohida turadi.
- **Kanallar.** `jobs.message_id → messages.id`, so‘ng `messages.chat_id → channels.chat_id`. Kanal manzili manbadagi `title` ustunida. Xabari topilmagan 2 738 ta e’lon kanal reytingiga kirmaydi. Katalogda nomi yo‘q 4 ta kanal `chat_id` bo‘yicha alohida sanaladi.
- Qolgan beshta yordamchi CSV qatorlari sanaladi. Foydalanuvchilar, aloqa ma’lumotlari va xabar matnlari omborga yuklanmaydi.

### Maoshlarni birxillashtirish

[Markaziy bank arxivi](https://cbu.uz/uz/arkhiv-kursov-valyut/json/all/2025-01-01/) bo‘yicha 2025-yil 1-yanvarda amal qilgan kurslar. Manbaning `Date` maydoni **2024-12-27**. Barcha e’lonlarga bitta kurs qo‘llandi.

| Bir birlik | UZS |
|---|---:|
| USD | 12 920,48 |
| EUR | 13 436,01 |
| RUB | 130,17 |
| UZS | 1,00 |

[salary.py](salary.py) oraliqning o‘rtasini oladi. Masalan, 500–1 500 USD uchun natija 12 920 480 so‘m. Faqat bitta chegara ko‘rsatilsa, shu qiymat olinadi. Yillik summa 12 ga bo‘linadi. Alohida bonus qo‘shilmaydi. Valyuta yozilmagan son UZS, davri yozilmagan summa oylik deb olinadi. Hisob `Decimal` bilan bajarilib, butun so‘mgacha yaxlitlanadi.

| Maosh matni holati | Vakansiyalar |
|---|---:|
| Bevosita hisoblangan | 13 582 |
| Bo‘sh yoki qiymat ko‘rsatilmagan | 559 |
| Kelishuv yoki suhbat asosida | 2 361 |
| Noaniq, buzilgan yoki bir necha xil talqinli | 4 018 |
| 500 ming – 200 mln so‘m oralig‘idan tashqarida | 1 311 |
| Kunlik, soatlik yoki boshqa taqqoslab bo‘lmaydigan davr | 785 |
| **Jami to‘ldirilgan** | **9 034** |

Aynan bo‘sh qiymatlar 19 ta, registrdan qat’i nazar aynan «Kelishiladi» yozilganlari 763 ta. Ikkalasi ham yuqoridagi guruhlarga kiradi. Qiymat chegaralari ma’lumot sifatini tekshirish uchun tanlangan taxmindir.

1. **4 263 ta** maosh bir xil kasbdagi bevosita o‘qilgan maoshlarning arifmetik o‘rtachasi bilan to‘ldirildi. Shundan 3 911 tasi asosiy kasbga to‘g‘ri keldi. Qolgan 352 tasida shu e’londagi qo‘shimcha kasblardan maoshi ma’lum kuzatuvlari eng ko‘pi olindi.
2. **4 771 ta** yozuvda kasb o‘rtachasini hisoblab bo‘lmadi. 2 776 tasida kasb nomi aniqlanmadi, 1 995 tasida tegishli kasblar bo‘yicha yaroqli maosh yo‘q. Bunday yozuvlar alohida `global` belgisi bilan umumiy o‘rtacha **6 331 009 so‘m** oldi.
3. To‘ldirilgan qiymatlar boshqa o‘rtachalarni hisoblashga kirmaydi. `salary_method`, `salary_reason` va `imputation_occupation_id` orqali manbani tekshirish mumkin. [verify.sql](verify.sql) kasb va umumiy o‘rtachalarni bazada qayta hisoblaydi.

## 2-topshiriq · Biznes tahlili

[SQL so‘rovlari](analysis.sql) va [natijalar, formulalar hamda xulosalar](RESULTS.md) bir xil tartibda berilgan. Toshkent shahri bilan boshqa hududlar o‘rtasidagi maosh farqi to‘ldirishdan oldin **28,33%**, to‘ldirishdan keyin **14,57%**. Shu sababli kanal va kasb reytinglarida faqat e’lonning o‘zidan olingan maoshlar ishlatiladi.

[Avtomatik tekshiruv](.github/workflows/check.yml) testlarni ishga tushiradi, vaqtinchalik PostgreSQL bazasiga ikki marta yuklaydi, yetti jadvalning tartiblangan qatorlarini solishtiradi va barcha biznes so‘rovlarini bajaradi.
