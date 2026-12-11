
import csv
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "sales_2026201224.csv"


def read_csv_rows(file_path):
    """CSV faylını sətir-sətir oxuyan generator."""
    with open(file_path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            yield row


def parse_amount(value):
    """Məbləği float tipinə çevirir."""
    try:
        return float(value.replace(",", "."))
    except (ValueError, AttributeError):
        return None


def aggregate_sales(file_path):
    """Kateqoriya və mağaza üzrə satış məbləğlərini hesablayır."""
    totals = defaultdict(float)
    invalid_count = 0
    valid_count = 0

    for row in read_csv_rows(file_path):
        amount = parse_amount(row["amount"])

        if amount is None:
            invalid_count += 1
            continue

        key = (row["category"], row["store"])
        totals[key] += amount
        valid_count += 1

    return totals, valid_count, invalid_count


def main():
    print("CSV DATA ENGINEERING ANALYSIS")
    print("-" * 45)

    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset tapılmadı: {DATA_FILE}")

    file_size = DATA_FILE.stat().st_size / (1024 * 1024)

    tracemalloc.start()
    start_time = time.perf_counter()

    totals, valid_count, invalid_count = aggregate_sales(DATA_FILE)

    elapsed_time = time.perf_counter() - start_time
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"Dataset: {DATA_FILE.name}")
    print(f"Fayl ölçüsü: {file_size:.2f} MB")
    print(f"Emal edilmiş düzgün sətirlər: {valid_count}")
    print(f"Çevrilə bilməyən məbləğlər: {invalid_count}")
    print(f"Kateqoriya-mağaza kombinasiyaları: {len(totals)}")
    print(f"İcra müddəti: {elapsed_time:.3f} saniyə")
    print(f"Pik Python yaddaş istifadəsi: {peak_memory / (1024 * 1024):.2f} MB")

    print("\nKATEQORİYA VƏ MAĞAZA ÜZRƏ SATIŞLAR")
    print("-" * 45)

    for (category, store), total in sorted(totals.items()):
        print(f"{category:15} | {store:15} | {total:.2f}")

    print("\nANALİZ TAMAMLANDI.")


if __name__ == "__main__":
    main()
