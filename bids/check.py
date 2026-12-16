"""Проверка GL-TR-2026-05. Python 3.10+, без внешних зависимостей и запросов в ЕИС."""
import csv
import json
from itertools import compress, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def minimum(rows):
    """Порядковые места здесь сквозные. По пустой таблице нижняя оценка неизвестна."""
    return max((row["rank"] for row in rows), default=None)


def verify():
    with (HERE / "rows.csv").open(encoding="utf8", newline="") as source:
        bids = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(source)]
    assert [tuple(row.values()) for row in bids] == [
        (204, 1, 7433740), (124, 13, 11009000), (185, 5, 8050000)
    ]
    print("Отмеченные номера  | Строк | Не меньше")
    expected = (None, 5, 13, 13, 1, 5, 13, 13)
    for selection, correct in zip(product((False, True), repeat=3), expected, strict=True):
        chosen = list(compress(bids, selection))
        result = minimum(chosen)
        assert result == correct, (selection, result)
        labels = ", ".join(str(row["bid_id"]) for row in chosen) or "—"
        print(f"{labels:18} | {len(chosen):5} | {result or 'неизвестно'}")

    sample = json.loads((HERE / "observations.json").read_text(encoding="utf8"))
    first = sample["results_2026_08_20"]
    rows = first["rows"].values()
    assert all(count == found + missing + error for count, found, missing, error in rows)
    totals = tuple(map(sum, zip(*rows, strict=True)))
    assert totals == (120, 115, 1, 4)
    assert first["single_row_tables"] == 113
    print("120 закупок, 115 таблиц, 113 с одной строкой")
    controls = sample["visible_rows_in_30"]
    assert sum(controls.values()) == 30 and controls["3"] == 2
    highest = sample["highest_rank_in_40"]
    assert sum(highest.values()) == 40
    assert sum(n for k, n in highest.items() if k not in ("unknown", "1")) == 7
    print("В 7 из 40 таблиц наибольший номер места больше единицы")

    protocols = sample["protocols_2026_08_31"]
    assert protocols["admitted_counts"] == [5, 2, 2, 2, 4]
    first, second, third = protocols["example"]["first_three_prices_rub"]
    assert second - first == 229699 and third - second == 1
    print(f"Отрыв первого от второго — {second - first} ₽, второго от третьего — {third - second} ₽")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Запустите Python без -O для проверки утверждений.")
    verify()
