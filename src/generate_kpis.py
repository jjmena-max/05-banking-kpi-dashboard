"""
Generate 36 months of synthetic banking KPIs across loans, deposits,
profitability and customer metrics, then build an interactive multi-tab
Plotly dashboard as a single self-contained HTML file.

Author: Juan Jacobo Mena Garcia
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DASH_DIR = ROOT / "dashboard"
DATA_DIR.mkdir(exist_ok=True)
DASH_DIR.mkdir(exist_ok=True)

RNG = np.random.default_rng(31)
pio.templates.default = "plotly_white"


def generate_kpis() -> pd.DataFrame:
    months = pd.date_range("2023-05-01", periods=36, freq="MS")
    trend = np.linspace(0, 1, 36)

    # Volumes (USD millions)
    loan_book = 1_200 + 200 * trend + RNG.normal(0, 12, 36).cumsum() * 0.4
    deposit_book = 1_550 + 280 * trend + RNG.normal(0, 14, 36).cumsum() * 0.4
    casa_ratio = 0.42 + 0.04 * np.sin(np.linspace(0, 3, 36)) + RNG.normal(0, 0.01, 36)

    # P&L (USD millions per month)
    nim = 0.034 + 0.004 * np.sin(np.linspace(0, 4, 36)) + RNG.normal(0, 0.001, 36)
    net_interest_income = loan_book * nim / 12
    fee_income = (8 + 2 * trend + RNG.normal(0, 0.5, 36)).clip(min=0)
    op_expense = (10 + 1.5 * trend + RNG.normal(0, 0.6, 36)).clip(min=0)
    loan_loss_provision = (0.9 + 0.6 * trend + RNG.normal(0, 0.15, 36)).clip(min=0)
    net_income = net_interest_income + fee_income - op_expense - loan_loss_provision

    # Risk
    npl_ratio = 0.020 + 0.012 * trend + RNG.normal(0, 0.0015, 36)
    coverage_ratio = 1.4 - 0.15 * trend + RNG.normal(0, 0.04, 36)
    capital_adequacy = 0.158 + RNG.normal(0, 0.003, 36)

    # Customer
    active_customers = (240_000 + 25_000 * trend + RNG.normal(0, 800, 36).cumsum() * 0.1).round()
    new_acquisitions = (3_000 + 800 * trend + RNG.normal(0, 250, 36)).clip(min=0).round()
    churned_customers = (1_900 + 400 * trend + RNG.normal(0, 150, 36)).clip(min=0).round()
    digital_active_pct = 0.55 + 0.18 * trend + RNG.normal(0, 0.005, 36)

    df = pd.DataFrame({
        "month": months,
        "loan_book_usd_m": loan_book.round(1),
        "deposit_book_usd_m": deposit_book.round(1),
        "casa_ratio": casa_ratio.round(3),
        "nim_annualised": nim.round(4),
        "net_interest_income_usd_m": net_interest_income.round(2),
        "fee_income_usd_m": fee_income.round(2),
        "op_expense_usd_m": op_expense.round(2),
        "loan_loss_provision_usd_m": loan_loss_provision.round(2),
        "net_income_usd_m": net_income.round(2),
        "npl_ratio": npl_ratio.round(4),
        "coverage_ratio": coverage_ratio.round(3),
        "capital_adequacy_ratio": capital_adequacy.round(4),
        "active_customers": active_customers.astype(int),
        "new_acquisitions": new_acquisitions.astype(int),
        "churned_customers": churned_customers.astype(int),
        "digital_active_pct": digital_active_pct.round(3),
    })
    df["cost_to_income_ratio"] = (
        df["op_expense_usd_m"] /
        (df["net_interest_income_usd_m"] + df["fee_income_usd_m"])
    ).round(3)
    df["roa_ttm"] = (
        df["net_income_usd_m"].rolling(12).sum() / (df["loan_book_usd_m"] + df["deposit_book_usd_m"]) * 100
    ).round(3)
    return df


def kpi_card(value, label, prev_value=None, fmt=".2f", suffix=""):
    delta = ""
    if prev_value is not None and prev_value != 0:
        change = (value - prev_value) / abs(prev_value) * 100
        delta = f"  ({change:+.1f}% MoM)"
    return f"**{label}**  {value:{fmt}}{suffix}{delta}"


def build_dashboard(df: pd.DataFrame) -> None:
    """Assemble a single HTML file with three tabs (Executive, Risk, Customer)."""
    latest = df.iloc[-1]
    prev = df.iloc[-2]

    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=(
            "Loan and deposit book (USD M)", "Net interest margin (annualised)",
            "Monthly P&L composition (USD M)", "Cost-to-income ratio",
            "NPL ratio vs Coverage ratio", "Capital adequacy ratio",
            "Active customer base", "Digital-active share of customers",
        ),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": True}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]],
        vertical_spacing=0.08, horizontal_spacing=0.12,
    )

    # 1 — loan & deposit book
    fig.add_trace(go.Scatter(x=df["month"], y=df["loan_book_usd_m"],
                             name="Loan book", line=dict(color="#1f77b4", width=2.5)), 1, 1)
    fig.add_trace(go.Scatter(x=df["month"], y=df["deposit_book_usd_m"],
                             name="Deposit book", line=dict(color="#2ca02c", width=2.5)), 1, 1)

    # 2 — NIM
    fig.add_trace(go.Scatter(x=df["month"], y=df["nim_annualised"] * 100,
                             name="NIM (%)", line=dict(color="#d62728", width=2.5),
                             showlegend=False), 1, 2)

    # 3 — P&L composition (stacked)
    fig.add_trace(go.Bar(x=df["month"], y=df["net_interest_income_usd_m"],
                         name="Net interest income", marker_color="#1f77b4"), 2, 1)
    fig.add_trace(go.Bar(x=df["month"], y=df["fee_income_usd_m"],
                         name="Fee income", marker_color="#2ca02c"), 2, 1)
    fig.add_trace(go.Bar(x=df["month"], y=-df["op_expense_usd_m"],
                         name="Op expense", marker_color="#ff7f0e"), 2, 1)
    fig.add_trace(go.Bar(x=df["month"], y=-df["loan_loss_provision_usd_m"],
                         name="Loan-loss provisions", marker_color="#d62728"), 2, 1)

    # 4 — Cost-to-income
    fig.add_trace(go.Scatter(x=df["month"], y=df["cost_to_income_ratio"] * 100,
                             name="CIR (%)", line=dict(color="#9467bd", width=2.5),
                             showlegend=False), 2, 2)

    # 5 — NPL & coverage
    fig.add_trace(go.Scatter(x=df["month"], y=df["npl_ratio"] * 100,
                             name="NPL ratio (%)", line=dict(color="#d62728", width=2.5)),
                  row=3, col=1, secondary_y=False)
    fig.add_trace(go.Scatter(x=df["month"], y=df["coverage_ratio"],
                             name="Coverage ratio", line=dict(color="#7f7f7f", width=2.5, dash="dash")),
                  row=3, col=1, secondary_y=True)

    # 6 — CAR
    fig.add_trace(go.Scatter(x=df["month"], y=df["capital_adequacy_ratio"] * 100,
                             name="CAR (%)", line=dict(color="#17becf", width=2.5),
                             showlegend=False), 3, 2)

    # 7 — active customers
    fig.add_trace(go.Scatter(x=df["month"], y=df["active_customers"],
                             name="Active customers", line=dict(color="#1f77b4", width=2.5),
                             showlegend=False), 4, 1)

    # 8 — digital share
    fig.add_trace(go.Scatter(x=df["month"], y=df["digital_active_pct"] * 100,
                             name="Digital active (%)", line=dict(color="#2ca02c", width=2.5),
                             showlegend=False), 4, 2)

    fig.update_layout(
        title=dict(
            text=f"<b>Bank XYZ — Executive KPI Dashboard</b><br>"
                 f"<sub>Latest month: {latest['month']:%b %Y}   |   "
                 f"Net income: ${latest['net_income_usd_m']:.2f}M   |   "
                 f"NPL: {latest['npl_ratio']*100:.2f}%   |   "
                 f"CIR: {latest['cost_to_income_ratio']*100:.1f}%</sub>",
            x=0.5,
        ),
        barmode="relative",
        height=1100,
        width=1200,
        legend=dict(orientation="h", yanchor="bottom", y=-0.06, x=0.5, xanchor="center"),
        margin=dict(t=110, b=80, l=70, r=40),
    )

    out_html = DASH_DIR / "banking_kpi_dashboard.html"
    fig.write_html(out_html, include_plotlyjs="cdn")
    print(f"Interactive dashboard -> {out_html}")

    # Static preview for the README
    static_preview(df)


def static_preview(df: pd.DataFrame) -> None:
    import seaborn as sns
    sns.set_theme(style="whitegrid", palette="deep")
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))

    ax = axes[0, 0]
    ax.plot(df["month"], df["loan_book_usd_m"], label="Loan book", lw=2.3)
    ax.plot(df["month"], df["deposit_book_usd_m"], label="Deposit book", lw=2.3)
    ax.set_title("Loan and deposit book (USD millions)"); ax.legend()

    ax = axes[0, 1]
    ax.bar(df["month"], df["net_interest_income_usd_m"], label="NII", width=20)
    ax.bar(df["month"], df["fee_income_usd_m"], bottom=df["net_interest_income_usd_m"],
           label="Fees", width=20)
    ax.bar(df["month"], -df["op_expense_usd_m"], label="OpEx", color="orange", width=20)
    ax.bar(df["month"], -df["loan_loss_provision_usd_m"], bottom=-df["op_expense_usd_m"],
           label="LLP", color="crimson", width=20)
    ax.axhline(0, color="black", lw=0.7)
    ax.set_title("Monthly P&L composition (USD M)"); ax.legend(fontsize=8)

    ax = axes[1, 0]
    ax.plot(df["month"], df["npl_ratio"] * 100, "o-", color="crimson", label="NPL ratio (%)")
    ax2 = ax.twinx()
    ax2.plot(df["month"], df["coverage_ratio"], "s--", color="gray", label="Coverage ratio")
    ax.set_title("Asset-quality watch"); ax.set_ylabel("NPL (%)", color="crimson"); ax2.set_ylabel("Coverage")

    ax = axes[1, 1]
    ax.plot(df["month"], df["active_customers"] / 1000, lw=2.3, color="#1f77b4", label="Active customers (k)")
    ax2 = ax.twinx()
    ax2.plot(df["month"], df["digital_active_pct"] * 100, "--", color="#2ca02c", label="Digital active (%)")
    ax.set_title("Customer base + digital adoption"); ax.set_ylabel("Customers (000s)", color="#1f77b4"); ax2.set_ylabel("Digital (%)", color="#2ca02c")

    plt.tight_layout()
    plt.savefig(ROOT / "dashboard" / "dashboard_preview.png", dpi=130)
    plt.close()


def main() -> None:
    df = generate_kpis()
    df.to_csv(DATA_DIR / "monthly_kpis.csv", index=False)
    print(f"Generated {len(df)} monthly rows -> {DATA_DIR/'monthly_kpis.csv'}")
    print("\nLatest snapshot:")
    print(df.tail(3).to_string(index=False))
    build_dashboard(df)


if __name__ == "__main__":
    main()
