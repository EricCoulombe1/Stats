"""Our Portfolio returns model: 8419 and 8420 81 St, Fort St. John.
Monthly cash flows to our own cash; IRR before income tax. Sources noted inline.
Run: python3 pf/fsj_model.py  (prints every figure used on the page)
"""
import json, sys
RATE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05   # planning rate (Eric's standard); page note shows actuals separately

def pmt(principal, annual_rate, years=30):
    # Canadian fixed-rate convention: semi-annual compounding, monthly payments
    r = (1 + annual_rate / 2) ** (1 / 6) - 1
    n = years * 12
    return principal * r / (1 - (1 + r) ** -n), r

def irr(cfs):
    lo, hi = -0.9, 3.0
    npv = lambda rate: sum(c / (1 + rate) ** (i / 12) for i, c in enumerate(cfs))
    for _ in range(300):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return mid

def ptt(price):  # BC property transfer tax
    return 0.01 * min(price, 200_000) + 0.02 * max(0, min(price, 2_000_000) - 200_000)

H = dict(
  p8419=dict(
    name="8419 81 St", price=640_000, value_base=640_000, start="2024-01",
    setup=10_000, legal=1_500,
    tax=5_604, insurance=2_388,                       # 2026 tax notice; current policy
    # Izon net operating income before tax/insurance, by calendar year (Buildium, cash basis)
    izon_noi_actual={2024: 37_397.90, 2025: 52_741.90, 2026: 46_081.97},
    rent=6_000,                                       # both units since May 2026
    other_costs=9_294,                                # last 12 months Izon costs less mgmt and placement fees
  ),
  p8420=dict(
    name="8420 81 St", price=690_000, value_base=650_000,   # price incl. ~C$40K furnishings; value held ex-furnishings
    start="2026-06", setup=5_000, legal=1_500,
    tax=5_511, insurance=2_786,                       # 2026 tax roll; Western Financial invoice
    izon_noi_actual={2026: 37_230.00 - 8_534.69},      # Jun-Nov 2026: 6 full months (Dec part-month excluded)
    actual_months_2026=6,
    rent=6_205,
    other_costs=round((8_534.69 - 3_723.00) / 6 * 12, 2),  # Jun-Nov Izon costs less mgmt, annualised
  ),
)
VAC, MGMT, RERENT = 0.04, 0.10, 1_500                  # 4% vacancy, Izon 10%, one placement every ~2 years
RENT_G, COST_G, SELL = 0.025, 0.03, 0.033

def normal_year(h, yrs_ahead=0):
    gross = h["rent"] * 12 * (1 + RENT_G) ** yrs_ahead
    collected = gross * (1 - VAC)
    costs = (collected * MGMT + (h["other_costs"] + RERENT + h["tax"] + h["insurance"]) * (1 + COST_G) ** yrs_ahead)
    return collected - costs

def model(h, growth):
    price = h["price"]; down = 0.2 * price; loan = price - down
    pay, r = pmt(loan, RATE)
    cash_in = down + ptt(price) + h["legal"] + h["setup"]
    y0, m0 = map(int, h["start"].split("-"))
    cfs = [-cash_in]; bal = loan
    for k in range(1, 121):
        y = y0 + (m0 - 1 + k - 1) // 12
        if y in h["izon_noi_actual"]:
            months = h.get("actual_months_2026", 12) if y == 2026 and "actual_months_2026" in h else 12
            noi = (h["izon_noi_actual"][y] / months) - (h["tax"] + h["insurance"]) / 12
        else:
            noi = normal_year(h, y - 2027) / 12
        bal = bal * (1 + r) - pay
        cfs.append(noi - pay)
    value = h["value_base"] * (1 + growth) ** 10
    cfs[-1] += value * (1 - SELL) - bal
    return irr(cfs), cash_in, pay

out = {"rate": RATE}
for key, h in H.items():
    pay = pmt(0.8 * h["price"], RATE)[0]
    ny = normal_year(h)
    actual_2026 = (h["izon_noi_actual"][2026] / h.get("actual_months_2026", 12)) - (h["tax"] + h["insurance"]) / 12
    res = {g: model(h, g)[0] for g in (0.0, 0.02, 0.035)}
    out[key] = dict(
        cash_in=round(model(h, 0)[1]), payment=round(pay),
        noi_2026_month=round(actual_2026), cf_2026_month=round(actual_2026 - pay),
        noi_normal_month=round(ny / 12), cf_normal_month=round(ny / 12 - pay),
        irr10={f"{g:.3f}": round(v * 100, 1) for g, v in res.items()},
    )
print(json.dumps(out, indent=1))
