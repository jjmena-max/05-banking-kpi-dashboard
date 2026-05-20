# Banking KPI Executive Dashboard

A self-contained **interactive dashboard** (single HTML, no server, no licence)
covering the metrics the executive team of a retail bank actually reads every
month: book size, NIM, P&L composition, asset-quality, capital adequacy, and
customer-engagement.

> **Why a dashboard, not a notebook.** When a portfolio shows a model, recruiters
> see a data scientist. When it shows a stakeholder-ready dashboard, they see
> an **analyst** — someone who translates numbers into a decision an executive
> can act on in 30 seconds.

---

## Tech stack

`Python 3.13` · `plotly` (interactive HTML) · `pandas` · `matplotlib` (static preview)

The same dataset (`data/monthly_kpis.csv`) is engineered to drop into a
**Power BI** or **Tableau** model directly — the dimensional layout
(`month` × measures) is exactly what those tools expect.

## What's in the dashboard

| Tile | KPI | Why it matters |
| --- | --- | --- |
| Loan & deposit book | Total volumes (USD M) | Growth narrative |
| Net interest margin | Annualised NIM | Pricing power & rate-cycle |
| Monthly P&L composition | NII + fees − opex − provisions | Where the money is made and lost |
| Cost-to-income ratio | CIR (%) | Operational efficiency |
| NPL vs Coverage | Credit-risk pair | Asset-quality watch |
| Capital adequacy | CAR (%) | Regulatory headroom |
| Active customer base | Count over time | Top-of-funnel health |
| Digital-active share | % of customers using app last 30d | Channel-shift strategy |

The Plotly dashboard is **interactive**: hover, zoom, toggle traces.

### Static preview

![Dashboard preview](dashboard/dashboard_preview.png)

### Interactive version

Open [`dashboard/banking_kpi_dashboard.html`](dashboard/banking_kpi_dashboard.html)
in any browser — no install required (Plotly is loaded from CDN).

---

## Dataset

36 months of synthetic but **internally consistent** KPIs:

- Loan book and deposit book grow with trend + cyclical noise.
- Net interest income is computed from `loan_book × NIM`.
- Cost-to-income ratio is computed from the underlying P&L lines.
- NPL ratio worsens with seasoning, coverage ratio softens accordingly.

Spec lives at the top of [`src/generate_kpis.py`](src/generate_kpis.py).

| Field | Unit |
| --- | --- |
| `loan_book_usd_m`, `deposit_book_usd_m` | USD millions |
| `casa_ratio` | CASA / total deposits, 0–1 |
| `nim_annualised` | Decimal (`0.034` = 3.40%) |
| `net_interest_income_usd_m`, `fee_income_usd_m`, `op_expense_usd_m`, `loan_loss_provision_usd_m`, `net_income_usd_m` | USD millions / month |
| `npl_ratio`, `coverage_ratio`, `capital_adequacy_ratio` | Decimals / ratios |
| `active_customers`, `new_acquisitions`, `churned_customers` | Counts |
| `digital_active_pct` | Decimal |
| `cost_to_income_ratio`, `roa_ttm` | Decimals (derived) |

---

## Headline numbers (latest month, Apr 2026)

| KPI | Value |
| --- | --- |
| Loan book | **$1,390.8M** |
| Deposit book | **$1,818.1M** |
| NIM (annualised) | **3.03%** |
| Cost-to-income ratio | **85.2%** |
| NPL ratio | **3.09%** |
| Capital adequacy ratio | **16.11%** |
| Active customers | **265,493** |
| Digital-active share | **73.1%** |

---

## How to run

```bash
pip install -r requirements.txt
python src/generate_kpis.py
# Open dashboard/banking_kpi_dashboard.html in your browser
```

The output is a **single self-contained HTML file** — no server, no licence,
no environment variables. Email it, host it, embed it; it just works.

---

## Power BI / Tableau notes

The dataset is dimensional-model friendly:

- **`month`** is the only date dimension. Add a date table that joins on it
  if you need fiscal-year roll-ups.
- All KPIs are **measures**, not facts — every column is already at the
  monthly grain, so no aggregation logic is required in DAX / Tableau calcs.
- A Power BI version would route the same numbers through DAX measures
  (e.g. `CIR = DIVIDE([Op Expense],[NII]+[Fee Income])`) — kept here in the
  CSV for portability.

---

## Repository structure

```
05-banking-kpi-dashboard/
├── README.md
├── requirements.txt
├── data/
│   └── monthly_kpis.csv
├── src/
│   └── generate_kpis.py
└── dashboard/
    ├── banking_kpi_dashboard.html      # interactive
    └── dashboard_preview.png           # static preview for the README
```

---

**Author** — Juan Jacobo Mena García · Economist, junior data analyst
[LinkedIn](https://www.linkedin.com/in/jacobomena-data/) · jacobomena103@gmail.com
