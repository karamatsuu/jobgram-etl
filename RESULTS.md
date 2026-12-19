# Jobgram · SQL tahlili

2024-yil 21-sentabr – 1-dekabr · 22 616 vakansiya · Oylik maoshlar so‘mda

[ETL va ma’lumot sifati](README.md) · [Barcha so‘rovlar](analysis.sql)

Hisoblar manbadagi e’lonlarni tavsiflaydi. Kanal qamrovi, qayta joylangan e’lonlar va maosh maydonining sifati sababli ularni butun mehnat bozoriga tatbiq etish cheklangan.

## 1. Dasturiy ta’minot sohasida qaysi ko‘nikmalar talabgir?

[SQL 1](analysis.sql#L1-L10) · `country_code = UZ` va dasturiy ta’minotga oid lavozim yoki kasb nomi bo‘yicha 268 ta vakansiya tanlandi. [Kalit so‘zlar](etl.py) dasturchilar, dasturiy ta’minot muhandislari, QA va DevOps vakansiyalarini qamrab oladi. Bitta vakansiya bir nechta ko‘nikmada qatnashishi mumkin.

| Ko‘nikma | Vakansiyalar |
|---|---:|
| javascript | 89 |
| html | 78 |
| css | 77 |
| java | 72 |
| react | 58 |

**Xulosa.** JavaScript 89 ta vakansiyada, ya’ni tanlangan e’lonlarning 33,21 foizida uchradi. Birinchi beshlikdagi HTML, CSS va React ham veb-dasturlashga talab borligini ko‘rsatadi.

## 2a. Toshkent shahri va hududlar o‘rtasidagi maosh farqi qancha?

[SQL 2a](analysis.sql#L12-L35) · Barcha sanalar bo‘yicha hududi aniqlangan 18 163 ta vakansiya. Hududlarga 12 viloyat va Qoraqalpog‘iston kiritildi. Toshkent viloyati poytaxtdan alohida. Har bir e’lon bir xil vaznga ega. Xorijiy, masofaviy va noaniq manzillar chiqarildi.

**Farq (%)** = 100 × (Toshkent shahri o‘rtachasi − hududlar o‘rtachasi) / hududlar o‘rtachasi. Avval to‘liq aniqlikda hisoblanib, so‘ng yaxlitlanadi.

| Namuna | Shahar, soni | Hududlar, soni | Shahar, so‘m | Hududlar, so‘m | Farq |
|---|---:|---:|---:|---:|---:|
| To‘ldirilgan qiymatlar bilan | 12 433 | 5 730 | 6 707 523 | 5 854 578 | 14,57% |
| Faqat maoshi ma’lum | 9 546 | 2 266 | 6 014 161 | 4 686 618 | 28,33% |

**Xulosa.** Toshkent shahridagi o‘rtacha oylik to‘ldirilgan ma’lumotlarda 852 945 so‘mga yoki 14,57 foizga yuqori. Faqat maoshi ma’lum e’lonlarda farq 28,33 foizga yetadi, shuning uchun natija to‘ldirish usuliga sezgir.

## 2b. Vakansiyalar soni qayerda tezroq o‘sgan?

[SQL 2b](analysis.sql#L37-L51) · 2024-yil 3–16-noyabr va 17–30-noyabr, chegaralar ham kiradi. Har ikkala oraliqda haftaning har bir kuni ikki marta uchraydi. Sentabr va dekabr to‘liq emas, oktabrning 22–25-kunlari bo‘yicha esa yozuvlar yo‘q.

**O‘sish (%)** = 100 × (ikkinchi davr soni − birinchi davr soni) / birinchi davr soni. Boshlang‘ich son nol bo‘lsa, foiz `NULL` bo‘ladi.

| Hudud | 3–16-noyabr | 17–30-noyabr | O‘zgarish | O‘sish |
|---|---:|---:|---:|---:|
| Toshkent viloyati | 22 | 33 | 11 | 50,00% |
| Qoraqalpog‘iston | 12 | 17 | 5 | 41,67% |
| Navoiy | 34 | 42 | 8 | 23,53% |
| Samarqand | 57 | 66 | 9 | 15,79% |
| Jizzax | 23 | 26 | 3 | 13,04% |
| Sirdaryo | 13 | 14 | 1 | 7,69% |
| Xorazm | 220 | 221 | 1 | 0,45% |
| Buxoro | 78 | 77 | -1 | -1,28% |
| Namangan | 39 | 35 | -4 | -10,26% |
| Farg‘ona | 148 | 131 | -17 | -11,49% |
| Andijon | 410 | 346 | -64 | -15,61% |
| Qashqadaryo | 35 | 26 | -9 | -25,71% |
| Surxondaryo | 25 | 15 | -10 | -40,00% |

**Xulosa.** Toshkent viloyati 22 tadan 33 taga ko‘tarilib, ham foizda (+50%), ham mutlaq sonda (+11) yetakchi bo‘ldi. Boshlang‘ich son kichik bo‘lgani uchun bu ikki haftalik o‘zgarishni uzoq muddatli tendensiya deb bo‘lmaydi.

## 3. Kam uchraydigan qaysi kasblarda maosh baland?

[SQL 3](analysis.sql#L53-L68) · Barcha mamlakatlar bo‘yicha e’lonlar asosiy kasbidan kelib chiqib sanaldi. Avval vakansiya soni o‘sish tartibida, teng bo‘lsa e’londan o‘qilgan o‘rtacha maosh kamayish tartibida saralandi. Kamida bitta yaroqli maosh shart.

| Manbadagi kasb | Vakansiyalar | Maoshi ma’lum | O‘rtacha, so‘m |
|---|---:|---:|---:|
| shashlichilik | 1 | 1 | 150 000 000 |
| senior engineer | 1 | 1 | 118 437 733 |
| menejer po rabote s klientami | 1 | 1 | 103 363 840 |
| delivery manager | 1 | 1 | 81 000 000 |
| ozon | 1 | 1 | 81 000 000 |

**Xulosa.** Yagona e’lonli kasblarda `shashlichilik` uchun 150 mln so‘m ko‘rsatilgan. Bu bitta keskin yuqori qiymat va manbadagi ehtimoliy xato sababli kadrlar tanqisligi haqida mustaqil dalil bera olmaydi.

### Bir nechta kuzatuv talab qilinsa, natija qanday o‘zgaradi?

[SQL 3b](analysis.sql#L70-L83) · 5–30 ta vakansiyasi va kamida 5 ta yaroqli maoshi bor kasblar olindi. `various …` kabi umumiy nomlar chiqarildi. UZ ustuni maoshi ma’lum e’lonlardan nechtasi O‘zbekiston kodi bilan kelganini bildiradi.

| Kasb | Vakansiyalar | Maoshi ma’lum | Shundan UZ | O‘rtacha, so‘m |
|---|---:|---:|---:|---:|
| software engineer | 13 | 9 | 3 | 74 052 788 |
| software developer | 15 | 5 | 2 | 62 965 806 |
| java developer | 7 | 5 | 5 | 25 136 526 |
| backend developer | 16 | 12 | 12 | 21 898 503 |
| real estate agent | 9 | 8 | 8 | 21 399 545 |

**Xulosa.** Software engineer o‘rtacha 74,05 mln so‘m bilan yetakchi, ammo 9 ta maoshdan 6 tasi UZ kodisiz. Java developer uchun barcha 5 ta maosh va backend developer uchun barcha 12 ta maosh O‘zbekiston kodi bilan qayd etilgan.

## 4. Qaysi kanallarda sifatli vakansiyalar ulushi yuqori?

[SQL 4](analysis.sql#L85-L105) · Sifatli e’lon uchun maosh bevosita e’londan olingan, oyiga kamida **8 000 000 so‘m** va kamida **3 xil ko‘nikma** bo‘lishi kerak. Bu tahlil uchun tanlangan mezon e’lonning aniqligi va maoshini o‘lchaydi. Kanalning ishonchliligi alohida tekshirilmagan.

Ulush = 100 × mezonga mos e’lonlar / kanaldagi barcha vakansiyalar. Maxrajga ko‘nikmasiz va maoshi to‘ldirilgan e’lonlar ham kiradi. Kamida 30 ta vakansiyali kanallar solishtirildi. Nomlar manbadagi holicha saqlandi.

| Kanal | Vakansiyalar | Mezonga mos | Ulush |
|---|---:|---:|---:|
| uzdev_jobs | 86 | 41 | 47,67% |
| Ro‘yxatsiz kanal 2 | 46 | 16 | 34,78% |
| jobmarket_uz | 115 | 15 | 13,04% |
| ish_qidiring | 546 | 57 | 10,44% |
| Ishga_marhamat_elonlari | 256 | 21 | 8,20% |
| ish_keremi | 1 184 | 91 | 7,69% |
| ishtoparkanal | 1 122 | 78 | 6,95% |
| vakansiya_bor_kerak_toshkent | 8 707 | 522 | 6,00% |
| TOSHKENTDA_ISHTOP_ISH_QIDIRISH | 1 094 | 57 | 5,21% |
| Toshkent_ishchi_kerak_bor_ishbor | 844 | 38 | 4,50% |
| ishtopuz_rasmiy | 1 355 | 60 | 4,43% |
| rabota_vakansiya_toshkent_ishlar | 574 | 23 | 4,01% |
| vakansiya_ish_bor_tez | 100 | 3 | 3,00% |
| Fargona_ish_bor_ishlar | 656 | 17 | 2,59% |
| Sevgi_va_dostlik_tanishuvlar_oz | 413 | 10 | 2,42% |
| Ro‘yxatsiz kanal 3 | 546 | 5 | 0,92% |
| Ro‘yxatsiz kanal 4 | 163 | 1 | 0,61% |
| ish_bor_andijo | 1 970 | 7 | 0,36% |
| toshkent_ish_kerak_elon | 44 | 0 | 0,00% |

**Xulosa.** Sifat ulushida `uzdev_jobs` yetakchi bo‘lib, 86 ta e’londan 41 tasi mezonga mos keldi (47,67%). Mos e’lonlarning mutlaq soni bo‘yicha `vakansiya_bor_kerak_toshkent` oldinda, unda 522 ta shunday e’lon bor (6,00%).

## 5. Qo‘shimcha savol · Qaysi kasblarda maoshni aniqlash osonroq?

[SQL 5](analysis.sql#L107) · Kamida 100 ta vakansiyali kasblarda maoshi oylik so‘mga aylantirilgan e’lonlar ulushi hisoblandi. Bo‘sh, kelishiladigan va izohlab bo‘lmaydigan qiymatlar suratga kirmaydi.

| Kasb | Vakansiyalar | Maoshi ma’lum | Ulush |
|---|---:|---:|---:|
| sotuvchi operator | 138 | 137 | 99,28% |
| call center operator | 493 | 450 | 91,28% |
| sotuv operatori | 159 | 142 | 89,31% |
| sotuv menejeri | 988 | 869 | 87,96% |
| operator | 727 | 576 | 79,23% |

**Xulosa.** Sotuvchi operator vakansiyalarining 138 tasidan 137 tasida oylik maoshni hisoblash mumkin bo‘ldi. Call center operator guruhida 493 tadan 450 tasida (91,28%) hisoblandi, ya’ni bu guruhda taxminiy qiymatlarga ehtiyoj ko‘proq.
