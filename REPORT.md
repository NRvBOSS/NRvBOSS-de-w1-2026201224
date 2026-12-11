# Week 1 — Python ilə Data Engineering

## 1. Dataset haqqında

Bu laboratoriya işində `gen_w1.py` generatoru vasitəsilə satış məlumatlarından ibarət CSV dataset yaradılmışdır.

- **Dataset:** `sales_2026201224.csv`
- **Sətirlərin sayı:** 1 092 856 (başlıq sətri xaric)
- **Fayl ölçüsü:** 45.28 MB
- **Kateqoriyaların sayı:** 6
- **Mağazaların sayı:** 4
- **Kateqoriya-mağaza kombinasiyalarının sayı:** 24

Dataset satış identifikatoru, məhsul kateqoriyası, mağaza, satış məbləği və satış tarixindən ibarətdir.

## 2. CSV məlumatlarının emalı

CSV faylı Python-un `csv.DictReader` aləti ilə sətir-sətir oxunmuşdur. Generator yanaşması bütün dataset-i eyni anda yaddaşa yükləmədən emal etməyə imkan vermişdir.

Dataset-dəki 1 092 856 sətrin 3 291-də (`0.301%`) `amount` dəyəri onluq ayırıcı kimi vergüllə yazılmışdır. Bu dəyərlər Python-un `float()` funksiyası ilə birbaşa çevrilə bilməzdi.

Problemi həll etmək üçün vergül nöqtə ilə əvəz edilmiş və daha sonra dəyər `float` tipinə çevrilmişdir. Nəticədə bütün məbləğlər uğurla emal edilmiş, normallaşdırmadan sonra çevrilə bilməyən dəyərlərin sayı 0 olmuşdur. Beləliklə, etibarlı satış məlumatları itirilməmişdir.

CSV analizi zamanı aşağıdakı nəticələr əldə edilmişdir:

- Düzgün emal edilmiş sətirlər: 1 092 856
- Vergüllə yazılmış məbləğlər: 3 291
- Normallaşdırmadan sonra çevrilə bilməyən məbləğlər: 0
- Kateqoriya-mağaza kombinasiyaları: 24
- Pik Python yaddaş istifadəsi: 0.19 MB
- İcra müddəti: 10.589 saniyə

## 3. Fayl formatlarının müqayisəsi

JSONL, Parquet Snappy və Parquet ZSTD formatları eyni dataset əsasında yoxlanılmışdır. Yazılma və oxunma müddətləri üç təkrarın ortalamasıdır.

| Format | Ölçü (MB) | Yazılma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---:|---:|---:|---:|
| JSONL | 111.46 | 9.820 | 0.278 | 0.287 |
| Parquet Snappy | 12.11 | 0.739 | 0.344 | 0.014 |
| Parquet ZSTD | 7.04 | 0.741 | 0.060 | 0.013 |

Nəticələrə əsasən Parquet ZSTD ən kiçik fayl ölçüsünü təmin etmişdir. JSONL faylı isə daha böyük həcm tutmuş və yazılma müddəti daha uzun olmuşdur.

Parquet sütun əsaslı format olduğu üçün yalnız `amount` sütununun oxunması daha səmərəli olmuşdur. Parquet ZSTD formatında bu əməliyyat 0.013 saniyə, Snappy formatında isə 0.014 saniyə çəkmişdir.

Bu dataset üçün saxlama həcmi və oxuma göstəricilərinə əsasən Parquet ZSTD daha əlverişli format hesab edilmişdir.

## 4. Pandas və DuckDB müqayisəsi

Eyni qruplaşdırma əməliyyatı Pandas və DuckDB ilə həyata keçirilmişdir. Pandas məlumatları 100 000 sətirlik hissələrlə emal etmişdir.

| Göstərici | Pandas | DuckDB |
|---|---:|---:|
| Kombinasiya sayı | 24 | 24 |
| İcra müddəti (s) | 7.597 | 0.187 |
| Pik Python yaddaşı (MB) | 8.18 | 0.01 |
| Çevrilə bilməyən məbləğ | 0 | 0 |

Hər iki alətin nəticələri müqayisə edilmiş və satış cəmlərinin eyni olduğu təsdiqlənmişdir. Bu ölçmədə DuckDB 0.187 saniyə, Pandas isə 7.597 saniyə nəticə göstərmişdir. Beləliklə, DuckDB bu sınaqda təxminən 40.6 dəfə daha sürətli olmuşdur.

Yaddaş göstəriciləri `tracemalloc` vasitəsilə ölçülmüşdür və yalnız Python yaddaş ayırmalarını əks etdirir. Bu göstəricilər prosesin bütün native yaddaş istifadəsini əhatə etmir.

## 5. Yekun

Bu laboratoriya işində CSV məlumatlarının sətir-sətir emalı, JSONL və Parquet formatlarına çevrilməsi, formatların performans müqayisəsi və Pandas ilə DuckDB vasitəsilə analitika həyata keçirilmişdir.

Aparılmış ölçmələrə əsasən:

- **CSV emalı:** Generator yanaşması ilə 1 092 856 sətir uğurla emal edilmişdir.
- **Məlumat keyfiyyəti:** Vergüllə yazılmış 3 291 məbləğ normallaşdırılmış və məlumat itkisi baş verməmişdir.
- **Fayl formatı:** Parquet ZSTD 7.04 MB ölçü ilə ən kiçik faylı yaratmışdır.
- **Analitika:** DuckDB bu ölçmədə Pandas-dan daha sürətli nəticə göstərmişdir.
- **Düzgünlük:** Pandas və DuckDB tərəfindən hesablanmış 24 kateqoriya-mağaza kombinasiyasının nəticələri uyğun gəlmişdir.

Nəticə olaraq, bu dataset üçün Parquet ZSTD saxlama baxımından, DuckDB isə qruplaşdırma əməliyyatının icra müddəti baxımından daha səmərəli nəticə göstərmişdir.