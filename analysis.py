"""
Re-analysis of an MSc Supply Chain Guru simulation: 3 regional DCs vs 1 central DC.

Inputs (both transcribed from the project's output tables):
  data/network_summary.csv  - simulation output per replication (4 per network)
  data/site_demand.csv      - demand, lead time and the reorder-point figures
                              originally reported for each site

Outputs:
  - printed comparison of the two networks
  - printed safety stock / reorder point recalculation
  - results/inventory_cost.png
"""
from statistics import NormalDist
from pathlib import Path

import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SERVICE_LEVEL = 0.95


def compare_networks(df: pd.DataFrame) -> pd.DataFrame:
    """Mean per network, difference, and Welch t-test on the 4 replications."""
    metrics = ["inventory_carrying_cost", "total_revenue", "total_profit",
               "total_demand"]
    rows = []
    for m in metrics:
        a = df.loc[df.network == "3DC", m]
        b = df.loc[df.network == "1DC", m]
        t, p = stats.ttest_ind(b, a, equal_var=False)
        rows.append({
            "metric": m,
            "3DC_mean": a.mean(),
            "1DC_mean": b.mean(),
            "1DC_vs_3DC_%": (b.mean() / a.mean() - 1) * 100,
            "welch_p": p,
        })
    return pd.DataFrame(rows).set_index("metric")


def reorder_points(sites: pd.DataFrame, service_level: float) -> pd.DataFrame:
    """Safety stock and reorder point for constant lead time, variable demand.

    SS  = z * sigma_d * sqrt(LT)
    ROP = mu_d * LT + SS
    RQ  = mu_d * LT   (the convention used in the original report, not an EOQ)

    z is the normal quantile of the service level (1.645 for 95%). The original
    report used the service level itself (0.95) as the multiplier, which
    understates safety stock.
    """
    z = NormalDist().inv_cdf(service_level)
    out = sites.copy()
    out["safety_stock"] = (z * out.sigma_daily_demand * out.lead_time_days ** 0.5).round()
    out["reorder_point"] = (out.avg_daily_demand * out.lead_time_days + out.safety_stock).round()
    out["reorder_qty"] = out.avg_daily_demand * out.lead_time_days
    return out[["network", "site", "report_safety_stock", "safety_stock",
                "report_reorder_point", "reorder_point", "reorder_qty"]], z


def plot_inventory_cost(df: pd.DataFrame, path: Path) -> None:
    piv = df.pivot(index="replication", columns="network", values="inventory_carrying_cost")
    ax = piv[["3DC", "1DC"]].plot(kind="bar", figsize=(7, 4), rot=0)
    ax.set_xlabel("Simulation replication")
    ax.set_ylabel("Inventory carrying cost")
    ax.set_title("Inventory carrying cost by replication: 3 DCs vs 1 DC")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


if __name__ == "__main__":
    pd.set_option("display.width", 140, "display.float_format", "{:,.4f}".format)

    results = pd.read_csv(ROOT / "data" / "network_summary.csv")
    print("== Network comparison (mean of 4 replications each) ==")
    print(compare_networks(results).to_string())
    print("\nA p-value above 0.05 means the difference could be run-to-run noise.\n")

    sites = pd.read_csv(ROOT / "data" / "site_demand.csv")
    table, z = reorder_points(sites, SERVICE_LEVEL)
    print(f"== Safety stock / reorder point (service level {SERVICE_LEVEL:.0%}, z = {z:.3f}) ==")
    print(table.to_string(index=False))

    plot_inventory_cost(results, ROOT / "results" / "inventory_cost.png")
    print("\nSaved results/inventory_cost.png")
