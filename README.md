# knapsack-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/frank881880/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/frank881880/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Fast exact 0/1 knapsack solver, built for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty.

The solver reads a batch of cases from `/input/<id>.in` and writes one line
per case — the maximum achievable total value — to `/output/<id>.out`.
(When `/input` does not exist it falls back to stdin/stdout, so it can be
tested locally by piping.)

Method, picked per case (n = usable items, i.e. weight <= W and value > 0):

- all items fit — answer is the sum of values;
- `n * W` small — DP over capacities, with a tight list-comprehension inner loop;
- `n * total value` small — DP over values (minimum weight per value);
- `n <= 30` — meet in the middle;
- many items with a tiny capacity — DP over capacities grouped by equal
  weight (within a group only the top-k values matter), which is far
  cheaper than `n * W` when `n >> W`.

Unusable items (weight > W) and zero-value items are filtered out first.
Python 3.13, standard library only, no network.

## Run it

```sh
python3 main.py < sample.txt
```

File mode (as the grader runs it):

```sh
mkdir -p /input /output
cp sample.txt /input/sample.in
python3 main.py
cat /output/sample.out
```

Verify the sample locally:

```sh
python3 check_sample.py
```
