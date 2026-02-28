import csv
import os
import random
from datetime import date, timedelta


def _clamp_int(value: float, min_value: int, max_value: int) -> int:
    return max(min_value, min(int(round(value)), max_value))


def _generate_cycle_days(rng: random.Random, mean: int, std: float) -> int:
    return _clamp_int(rng.gauss(mean, std), 1, 60)


def _build_sales_ids(prefix: str, count: int) -> list[str]:
    return [f"{prefix}{i}" for i in range(1, count + 1)]


def generate_business_simulation(
    total_leads: int = 1000,
    days: int = 90,
    seed: int = 42,
) -> list[dict]:
    rng = random.Random(seed)

    group_config = {
        "A": {
            "sales_ids": _build_sales_ids("A", 5),
            "daily_per_sales": 2,
            "win_rate": 0.08,
            "cycle_mean": 12,
            "cycle_std": 3.0,
        },
        "B": {
            "sales_ids": _build_sales_ids("B", 5),
            "daily_per_sales": 5,
            "win_rate": 0.15,
            "cycle_mean": 7,
            "cycle_std": 2.0,
        },
    }

    start_date = date.today() - timedelta(days=days - 1)

    all_leads: list[dict] = []
    lead_seq = 1
    for day_offset in range(days):
        create_date = start_date + timedelta(days=day_offset)
        for group_type, cfg in group_config.items():
            for sales_id in cfg["sales_ids"]:
                for _ in range(cfg["daily_per_sales"]):
                    cycle_days = _generate_cycle_days(
                        rng, cfg["cycle_mean"], cfg["cycle_std"]
                    )
                    close_date = create_date + timedelta(days=cycle_days)
                    is_won = 1 if rng.random() < cfg["win_rate"] else 0
                    all_leads.append(
                        {
                            "lead_id": lead_seq,
                            "sales_id": sales_id,
                            "group_type": group_type,
                            "create_date": create_date.isoformat(),
                            "close_date": close_date.isoformat(),
                            "is_won": is_won,
                        }
                    )
                    lead_seq += 1

    per_group_counts = {
        group: len(cfg["sales_ids"]) * cfg["daily_per_sales"] * days
        for group, cfg in group_config.items()
    }
    total_possible = sum(per_group_counts.values())
    target_counts = {
        group: int(round(total_leads * count / total_possible))
        for group, count in per_group_counts.items()
    }
    diff = total_leads - sum(target_counts.values())
    if diff != 0:
        target_counts["B"] += diff

    grouped = {"A": [], "B": []}
    for row in all_leads:
        grouped[row["group_type"]].append(row)

    sampled = []
    for group_type, rows in grouped.items():
        sampled.extend(rng.sample(rows, target_counts[group_type]))

    rng.shuffle(sampled)
    for idx, row in enumerate(sampled, start=1):
        row["lead_id"] = idx

    return sampled


def save_to_csv(rows: list[dict], output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fieldnames = [
        "lead_id",
        "sales_id",
        "group_type",
        "create_date",
        "close_date",
        "is_won",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _print_summary(rows: list[dict]) -> None:
    if not rows:
        print("No data generated.")
        return
    totals = {"A": 0, "B": 0}
    wins = {"A": 0, "B": 0}
    cycles = {"A": [], "B": []}
    for row in rows:
        group = row["group_type"]
        totals[group] += 1
        wins[group] += row["is_won"]
        create_date = date.fromisoformat(row["create_date"])
        close_date = date.fromisoformat(row["close_date"])
        cycles[group].append((close_date - create_date).days)

    print(f"Total leads: {len(rows)}")
    for group in ("A", "B"):
        win_rate = wins[group] / totals[group] if totals[group] else 0
        avg_cycle = sum(cycles[group]) / len(cycles[group]) if cycles[group] else 0
        print(
            f"Group {group} - leads: {totals[group]}, "
            f"win_rate: {win_rate:.2%}, avg_cycle_days: {avg_cycle:.2f}"
        )


def main() -> None:
    output_path = os.path.join(
        os.path.dirname(__file__), "evals", "datasets", "business_simulation.csv"
    )
    rows = generate_business_simulation()
    save_to_csv(rows, output_path)
    _print_summary(rows)
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
