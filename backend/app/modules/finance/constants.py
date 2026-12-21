"""Tunable thresholds and limits of the finance engine, in one place."""

# Debt-to-income risk bands: below LOW is "low", above HIGH is "high".
DTI_LOW_BELOW = 0.30
DTI_HIGH_ABOVE = 0.50

# A simulated payoff that runs longer than this is treated as non-converging.
MAX_SIMULATION_MONTHS = 600

# Balances at or below this (in EGP) count as fully paid; absorbs float residue.
EPSILON = 0.005

# Two totals closer than this (in EGP) are considered a tie.
COST_TIE_TOLERANCE = 0.01
