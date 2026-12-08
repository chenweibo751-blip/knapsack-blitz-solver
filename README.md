# 0/1 Knapsack Blitz Solver

Exact fast 0/1 knapsack solver: SWAR packed-field DP executed in C-speed
bignum arithmetic, ratio-sorted branch-and-bound with a fractional bound,
and meet-in-the-middle as an exact fallback. The algorithm is chosen
adaptively per instance (size, capacity, weight/value correlation).

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/chenweibo751-blip/knapsack-blitz-solver/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/chenweibo751-blip/knapsack-blitz-solver/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Run `python3 main.py < input.txt`; it reads T cases from stdin and prints
the exact optimal total value per case.
