
import time
import tracemalloc
from pathlib import Path

import pandas as pd
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "sales_2026201224.csv"
CHUNK_SIZE = 100_000


def normalize_amount(series):
    return pd.to_numeric(
        series.astype("string").str.replace(",", ".", regex=False),
        errors="coerce"
    )


def aggregate_pandas():
    totals = {}
    invalid_count = 0

    for chunk in pd.read_csv(
        CSV_FILE,
        encoding="utf-8",
        dtype={"amount": "string"},
        chunksize=CHUNK_SIZE
    ):
        chunk["amount"] = normalize_amount(chunk["amount"])

        invalid_count += int(chunk["amount"].isna().sum())

        grouped = (
            chunk.dropna(subset=["amount"])
            .groupby(["category", "store"])["amount"]
            .sum()
        )

        for key, value in grouped.items():
            totals[key] = totals.get(key, 0.0) + float(value)

    return totals, invalid_count


def aggregate_duckdb():
    connection = duckdb.connect(":memory:")

    try:
        csv_path = str(CSV_FILE).replace("\\", "/")
        query = f"""
            SELECT
                category,
                store,
                SUM(TRY_CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total,
                COUNT(*) FILTER (
                    WHERE TRY_CAST(REPLACE(amount, ',', '.') AS DOUBLE) IS NULL
                ) AS invalid_count
            FROM read_csv_auto('{csv_path}', header = true, all_varchar = true)
            GROUP BY category, store
        """

        rows = connection.execute(query).fetchall()

        totals = {
            (row[0], row[1]): float(row[2])
            for row in rows
        }

        invalid_count = sum(row[3] for row in rows)

        return totals, invalid_count

    finally:
        connection.close()


def measure(function):
    tracemalloc.start()
    start = time.perf_counter()

    result = function()

    elapsed = time.perf_counter() - start
    _, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb = peak_memory / (1024 * 1024)

    return result, elapsed, peak_mb


def main():
    print("PANDAS VS DUCKDB")
    print("=" * 65)

    pandas_result, pandas_time, pandas_memory = measure(aggregate_pandas)
    duckdb_result, duckdb_time, duckdb_memory = measure(aggregate_duckdb)

    pandas_totals, pandas_invalid = pandas_result
    duckdb_totals, duckdb_invalid = duckdb_result

    print(f"Pandas kombinasiyaları: {len(pandas_totals)}")
    print(f"DuckDB kombinasiyaları: {len(duckdb_totals)}")

    print(f"\nPandas icra müddəti: {pandas_time:.3f} saniyə")
    print(f"DuckDB icra müddəti: {duckdb_time:.3f} saniyə")

    print(f"\nPandas pik Python yaddaşı: {pandas_memory:.2f} MB")
    print(f"DuckDB pik Python yaddaşı: {duckdb_memory:.2f} MB")

    print(f"\nPandas çevrilə bilməyən məbləğlər: {pandas_invalid}")
    print(f"DuckDB çevrilə bilməyən məbləğlər: {duckdb_invalid}")

    same_keys = pandas_totals.keys() == duckdb_totals.keys()

    same_values = same_keys and all(
        abs(pandas_totals[key] - duckdb_totals[key]) < 0.01
        for key in pandas_totals
    )

    print("\nNƏTİCƏLƏRİN YOXLAMASI")
    print("-" * 65)
    print(f"Eyni kombinasiyalar: {same_keys}")
    print(f"Eyni satış nəticələri: {same_values}")

    if same_values and pandas_invalid == duckdb_invalid:
        print("UĞURLU: Hər iki alətin nəticələri uyğun gəlir.")
    else:
        print("XƏBƏRDARLIQ: Nəticələr arasında fərq aşkarlandı.")

    print("\nPANDAS SATIŞ NƏTİCƏLƏRİ")
    print("-" * 65)

    for (category, store), total in sorted(pandas_totals.items()):
        print(f"{category:15} | {store:15} | {total:.2f}")


if __name__ == "__main__":
    main()
