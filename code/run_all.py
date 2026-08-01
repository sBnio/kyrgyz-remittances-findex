"""
Run the full replication: data construction, all tables, both figures.

    cd code
    python run_all.py

Outputs are written to output/ as CSV tables and PNG figures.
"""

import sys
import time

import analysis
import figures
from build_data import load_all
from config import OUTPUT, describe_files


def main() -> int:
    start = time.time()

    print("=" * 70)
    print("Remittances and Digital Financial Inclusion in Kyrgyzstan")
    print("Replication package")
    print("=" * 70)

    print("\n[1/3] Loading and constructing data ...")
    print(f"      {describe_files()}")
    w24, w21, pooled = load_all()
    n_analysis = int(w24["remit"].notna().sum())
    print(f"      2024 wave: {len(w24)} observations "
          f"({n_analysis} with non-missing remittance status)")
    print(f"      2021 wave: {len(w21)} observations")
    print(f"      pooled:    {len(pooled)} observations")

    print("\n[2/3] Estimating models and building tables ...")
    analysis.main()

    print("\n[3/3] Generating figures ...")
    figures.main()

    elapsed = time.time() - start
    print("\n" + "=" * 70)
    print(f"Replication complete in {elapsed:.1f} seconds.")
    print(f"Output written to: {OUTPUT}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
