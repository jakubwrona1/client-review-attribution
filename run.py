import argparse
import os
import sys
import pandas as pd

# Ensure we can import from src/ when running from repo root
sys.path.append(os.path.dirname(__file__))

from src.brinson import brinson_fachler


def main():
    parser = argparse.ArgumentParser(
        description="Run Brinson–Fachler attribution on an input CSV and save outputs."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to input CSV (e.g., data/sample_input.csv)",
    )
    parser.add_argument(
        "--outdir",
        "-o",
        default="outputs",
        help="Output directory (default: outputs)",
    )
    args = parser.parse_args()

    # Load input
    df = pd.read_csv(args.input)

    # Run attribution
    out, totals = brinson_fachler(df)

    # Sort (keep TOTAL last if it exists)
    if "TOTAL" in set(out["group"]):
        groups_only = out[out["group"] != "TOTAL"].sort_values("total_effect", ascending=False)
        total_only = out[out["group"] == "TOTAL"]
        pretty = pd.concat([groups_only, total_only], ignore_index=True)
    else:
        pretty = out.sort_values("total_effect", ascending=False)

    # Ensure output directory exists
    os.makedirs(args.outdir, exist_ok=True)

    # Save outputs
    table_path = os.path.join(args.outdir, "attribution_table.csv")
    pretty.to_csv(table_path, index=False)

    # Make chart
    try:
        import matplotlib.pyplot as plt

        plot_df = pretty[pretty["group"] != "TOTAL"] if "TOTAL" in set(pretty["group"]) else pretty

        plt.figure()
        plt.bar(plot_df["group"], plot_df["total_effect"])
        plt.xticks(rotation=30, ha="right")
        plt.title("Attribution: Total Effect by Group")
        plt.tight_layout()

        chart_path = os.path.join(args.outdir, "attribution_total_effect.png")
        plt.savefig(chart_path, dpi=200)
        plt.close()

        print(f"Saved: {table_path}")
        print(f"Saved: {chart_path}")
    except Exception as e:
        print(f"Saved: {table_path}")
        print("Chart generation failed (matplotlib issue). Error:")
        print(e)

    # Print summary to terminal (nice recruiter signal)
    print("\nSummary")
    print("-------")
    print(f"Portfolio return:  {totals['R_port']:.4%}")
    print(f"Benchmark return:  {totals['R_bench']:.4%}")
    print(f"Active return:     {totals['active']:.4%}")
    print(f"Recon error:       {totals['recon_error']:.2e}")


if __name__ == "__main__":
    main()