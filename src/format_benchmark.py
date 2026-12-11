
import csv
import json
import time
import statistics
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.json as pajson
import pyarrow.parquet as pq


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "sales_2026201224.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

JSONL_FILE = OUTPUT_DIR / "sales.jsonl"
SNAPPY_FILE = OUTPUT_DIR / "sales_snappy.parquet"
ZSTD_FILE = OUTPUT_DIR / "sales_zstd.parquet"

REPEATS = 3


def convert_to_jsonl():
    with open(CSV_FILE, "r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)

        with open(JSONL_FILE, "w", encoding="utf-8") as target:
            for row in reader:
                target.write(json.dumps(row, ensure_ascii=False) + "\n")


def convert_to_parquet(output_file, compression):
    column_types = {
        "id": pa.string(),
        "category": pa.string(),
        "store": pa.string(),
        "amount": pa.string(),
        "sold_at": pa.string(),
    }

    reader = pacsv.open_csv(
        CSV_FILE,
        convert_options=pacsv.ConvertOptions(column_types=column_types)
    )

    writer = None

    try:
        for batch in reader:
            table = pa.Table.from_batches([batch])

            if writer is None:
                writer = pq.ParquetWriter(
                    output_file,
                    table.schema,
                    compression=compression
                )

            writer.write_table(table)
    finally:
        if writer is not None:
            writer.close()


def measure_write(function):
    times = []

    for _ in range(REPEATS):
        start = time.perf_counter()
        function()
        times.append(time.perf_counter() - start)

    return statistics.mean(times)


def measure_read(function):
    times = []

    for _ in range(REPEATS):
        start = time.perf_counter()
        table = function()
        times.append(time.perf_counter() - start)
        del table

    return statistics.mean(times)


def file_size(path):
    return path.stat().st_size / (1024 * 1024)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    formats = [
        ("JSONL", JSONL_FILE, convert_to_jsonl,
         lambda: pajson.read_json(JSONL_FILE),
         lambda: pajson.read_json(JSONL_FILE).select(["amount"])),

        ("Parquet Snappy", SNAPPY_FILE,
         lambda: convert_to_parquet(SNAPPY_FILE, "snappy"),
         lambda: pq.read_table(SNAPPY_FILE),
         lambda: pq.read_table(SNAPPY_FILE, columns=["amount"])),

        ("Parquet ZSTD", ZSTD_FILE,
         lambda: convert_to_parquet(ZSTD_FILE, "zstd"),
         lambda: pq.read_table(ZSTD_FILE),
         lambda: pq.read_table(ZSTD_FILE, columns=["amount"])),
    ]

    print("FORMAT BENCHMARK")
    print("=" * 85)
    print(f"{'Format':<18} {'Size MB':>10} {'Write s':>10} "
          f"{'Full read s':>13} {'Amount read s':>15}")

    for name, path, convert, full_read, amount_read in formats:
        write_time = measure_write(convert)
        full_read_time = measure_read(full_read)
        amount_read_time = measure_read(amount_read)

        print(
            f"{name:<18} {file_size(path):>10.2f} "
            f"{write_time:>10.3f} {full_read_time:>13.3f} "
            f"{amount_read_time:>15.3f}"
        )

    print("=" * 85)
    print("Bütün ölçmələr 3 təkrarın ortalamasıdır.")
    print(f"Nəticə faylları: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
