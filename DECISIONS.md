# DECISIONS — Week 1 Data Engineering

## Decision 1: CSV faylının sətir-sətir oxunması

- **Seçilən yanaşma:** Python `csv.DictReader` və generator funksiyası.
- **Alternativ:** Dataset-i bütövlükdə Pandas DataFrame-ə yükləmək.
- **Səbəb:** Dataset 45.28 MB və 1 092 856 məlumat sətrindən ibarətdir. Generator yanaşması bütün məlumatı yaddaşa yükləmədən emal etməyə imkan verir. Ölçmədə pik Python yaddaş istifadəsi 0.19 MB olmuşdur.

## Decision 2: Parquet ZSTD formatının seçilməsi

- **Seçilən yanaşma:** Parquet ZSTD.
- **Alternativ:** JSONL və Parquet Snappy.
- **Səbəb:** Öz dataset-imdə ZSTD 7.04 MB fayl yaradıb. Snappy 12.11 MB, JSONL isə 111.46 MB olub. ZSTD həmçinin tam oxuma zamanı 0.060 saniyə nəticə göstərib.

## Decision 3: DuckDB ilə analitika

- **Seçilən yanaşma:** DuckDB SQL sorğusu.
- **Alternativ:** Pandas ilə chunksize əsasında qruplaşdırma.
- **Səbəb:** Hər iki alət eyni 24 kateqoriya-mağaza kombinasiyasını və eyni satış nəticələrini qaytarıb. Ölçmədə DuckDB 0.187 saniyə, Pandas isə 7.597 saniyə işləyib.

## Decision 4: Məbləğlərin normallaşdırılması

- **Seçilən yanaşma:** `amount` sütunundakı vergülləri nöqtə ilə əvəz edib ədədi tipə çevirmək.
- **Alternativ:** Vergüllə yazılmış dəyərləri etibarsız hesab edib kənarlaşdırmaq.
- **Səbəb:** Dataset generatoru bəzi məbləğləri onluq vergüllə yaradır. Bunlar səhv məlumat deyil, fərqli ədədi yazılışdır. Normallaşdırma nəticəsində bütün məbləğlər uğurla çevrilib və məlumat itkisi baş verməyib.