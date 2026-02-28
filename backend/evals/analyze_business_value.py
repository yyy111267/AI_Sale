import os

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


matplotlib.use("Agg")


DATA_PATH = os.path.join(
    os.path.dirname(__file__), "datasets", "business_simulation.csv"
)
REPORT_DIR = os.path.join(os.path.dirname(__file__), "reports")
TOTAL_DAYS = 90


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["create_date"] = pd.to_datetime(df["create_date"])
    df["close_date"] = pd.to_datetime(df["close_date"])
    df["cycle_days"] = (df["close_date"] - df["create_date"]).dt.days
    return df


def compute_kpis(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby("group_type")
    totals = grouped.size().rename("total_leads")
    wins = grouped["is_won"].sum().rename("won_leads")
    sales_count = grouped["sales_id"].nunique().rename("sales_count")
    conversion_rate = (wins / totals).rename("conversion_rate")
    efficiency = (totals / (sales_count * TOTAL_DAYS)).rename("efficiency")
    cycle_mean = (
        df[df["is_won"] == 1]
        .groupby("group_type")["cycle_days"]
        .mean()
        .rename("avg_cycle_days")
    )

    kpis = pd.concat(
        [totals, wins, sales_count, conversion_rate, efficiency, cycle_mean], axis=1
    ).reset_index()
    return kpis


def plot_conversion(kpis: pd.DataFrame, output_dir: str) -> None:
    plt.figure(figsize=(6, 4))
    sns.barplot(
        data=kpis,
        x="group_type",
        y="conversion_rate",
        palette=["#6c757d", "#2ca02c"],
    )
    plt.title("Conversion Rate Comparison")
    plt.xlabel("Group")
    plt.ylabel("Conversion Rate")
    plt.ylim(0, max(0.2, kpis["conversion_rate"].max() * 1.2))
    plt.gca().yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "conversion_comparison.png"), dpi=150)
    plt.close()


def plot_cycle_distribution(df: pd.DataFrame, output_dir: str) -> None:
    won_df = df[df["is_won"] == 1].copy()
    plt.figure(figsize=(7, 4))
    sns.histplot(
        data=won_df,
        x="cycle_days",
        hue="group_type",
        bins=20,
        kde=True,
        element="step",
        palette=["#6c757d", "#2ca02c"],
    )
    plt.title("Sales Cycle Distribution (Won Deals)")
    plt.xlabel("Cycle Days")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "cycle_distribution.png"), dpi=150)
    plt.close()


def plot_efficiency_trend(df: pd.DataFrame, output_dir: str) -> None:
    daily = (
        df.groupby(["group_type", "create_date"])
        .size()
        .rename("daily_leads")
        .reset_index()
    )
    sales_counts = df.groupby("group_type")["sales_id"].nunique().to_dict()
    daily["per_sales"] = daily.apply(
        lambda row: row["daily_leads"] / sales_counts[row["group_type"]], axis=1
    )

    plt.figure(figsize=(8, 4))
    sns.lineplot(
        data=daily,
        x="create_date",
        y="per_sales",
        hue="group_type",
        palette=["#6c757d", "#2ca02c"],
    )
    plt.title("Daily Efficiency per Sales")
    plt.xlabel("Date")
    plt.ylabel("Leads per Sales")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "efficiency_trend.png"), dpi=150)
    plt.close()


def print_report(kpis: pd.DataFrame) -> None:
    kpi_map = {row["group_type"]: row for _, row in kpis.iterrows()}
    a = kpi_map.get("A")
    b = kpi_map.get("B")
    if not a or not b:
        print("数据不足，无法生成完整评测摘要。")
        return

    conv_a = a["conversion_rate"]
    conv_b = b["conversion_rate"]
    conv_uplift = (conv_b - conv_a) / conv_a if conv_a else 0
    eff_a = a["efficiency"]
    eff_b = b["efficiency"]
    eff_uplift = (eff_b - eff_a) / eff_a if eff_a else 0
    cycle_a = a["avg_cycle_days"]
    cycle_b = b["avg_cycle_days"]
    cycle_reduction = (cycle_a - cycle_b) / cycle_a if cycle_a else 0

    print("=== 业务价值评测报告摘要 ===")
    print(
        f"转化率：A组 {conv_a:.2%} -> B组 {conv_b:.2%}，提升 {conv_uplift:.2%}"
    )
    print(
        f"人均日处理量：A组 {eff_a:.2f} -> B组 {eff_b:.2f}，提升 {eff_uplift:.2%}"
    )
    print(
        f"平均成交周期：A组 {cycle_a:.2f} 天 -> B组 {cycle_b:.2f} 天，缩短 {cycle_reduction:.2%}"
    )


def main() -> None:
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"数据文件不存在：{DATA_PATH}")

    os.makedirs(REPORT_DIR, exist_ok=True)
    df = load_data(DATA_PATH)
    kpis = compute_kpis(df)

    print("=== KPI 对比 ===")
    print(
        kpis[
            [
                "group_type",
                "total_leads",
                "won_leads",
                "conversion_rate",
                "efficiency",
                "avg_cycle_days",
            ]
        ].to_string(index=False)
    )

    plot_conversion(kpis, REPORT_DIR)
    plot_cycle_distribution(df, REPORT_DIR)
    plot_efficiency_trend(df, REPORT_DIR)
    print_report(kpis)


if __name__ == "__main__":
    main()
