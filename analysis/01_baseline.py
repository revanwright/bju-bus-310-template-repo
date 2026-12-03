"""Step 1: reproduce the class baseline before any new work."""
from common import run_query

df = run_query("01_baseline_completed_fares.sql")
n, mean, sd = len(df), df["total_fare"].mean(), df["total_fare"].std()
print(f"Completed trips: {n:,} | mean fare ${mean:.2f} | SD ${sd:.2f}")
assert n == 16827 and round(mean, 2) == 35.93 and round(sd, 2) == 26.44, "Baseline mismatch"
print("Baseline matches the class numbers (16,827 / $35.93 / $26.44).")
