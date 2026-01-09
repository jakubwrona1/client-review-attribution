import pandas as pd

REQUIRED_COLS = {"group", "w_port", "r_port", "w_bench", "r_bench"}


def brinson_fachler(df: pd.DataFrame, tol: float = 1e-10):
    """
    Brinson–Fachler single-period arithmetic attribution.

    Input:
      One row per group (e.g., Equity/Bonds/Cash) with:
      group, w_port, r_port, w_bench, r_bench

    Output:
      - out: per-group allocation/selection/interaction/total_effect (+ TOTAL row)
      - totals: portfolio return, benchmark return, active return, recon error, weight sums
    """
    # --- 1) Basic schema checks ---
    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    x = df.copy()

    # --- 2) Missing values check ---
    if x[list(REQUIRED_COLS)].isna().any().any():
        raise ValueError("Input contains missing values (NaN). Please fill or remove them.")

    # --- 3) Convert to numeric & validate ---
    for c in ["w_port", "r_port", "w_bench", "r_bench"]:
        x[c] = pd.to_numeric(x[c], errors="raise")

    if (x["w_port"] < 0).any() or (x["w_bench"] < 0).any():
        raise ValueError("Weights must be non-negative.")

    # --- 4) Weight sum checks ---
    w_port_sum = x["w_port"].sum()
    w_bench_sum = x["w_bench"].sum()

    if abs(w_port_sum - 1.0) > tol:
        raise ValueError(f"Portfolio weights must sum to 1. Currently: {w_port_sum}")
    if abs(w_bench_sum - 1.0) > tol:
        raise ValueError(f"Benchmark weights must sum to 1. Currently: {w_bench_sum}")

    # --- 5) Total returns ---
    R_port = (x["w_port"] * x["r_port"]).sum()
    R_bench = (x["w_bench"] * x["r_bench"]).sum()
    active = R_port - R_bench

    # --- 6) Brinson–Fachler effects ---
    x["allocation"] = (x["w_port"] - x["w_bench"]) * (x["r_bench"] - R_bench)
    x["selection"] = x["w_bench"] * (x["r_port"] - x["r_bench"])
    x["interaction"] = (x["w_port"] - x["w_bench"]) * (x["r_port"] - x["r_bench"])
    x["total_effect"] = x["allocation"] + x["selection"] + x["interaction"]

    sum_effects = x["total_effect"].sum()
    recon_error = active - sum_effects

    # --- 7) Add TOTAL row (report-style) ---
    total_row = pd.DataFrame(
        {
            "group": ["TOTAL"],
            "w_port": [x["w_port"].sum()],
            "r_port": [float("nan")],   # not meaningful as a single number here
            "w_bench": [x["w_bench"].sum()],
            "r_bench": [float("nan")],  # not meaningful as a single number here
            "allocation": [x["allocation"].sum()],
            "selection": [x["selection"].sum()],
            "interaction": [x["interaction"].sum()],
            "total_effect": [x["total_effect"].sum()],
        }
    )

    out = pd.concat([x, total_row], ignore_index=True)

    totals = {
        "R_port": float(R_port),
        "R_bench": float(R_bench),
        "active": float(active),
        "sum_effects": float(sum_effects),
        "recon_error": float(recon_error),
        "w_port_sum": float(w_port_sum),
        "w_bench_sum": float(w_bench_sum),
    }

    return out, totals