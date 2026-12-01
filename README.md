# Proportional Voting in Canada

What would the 2021 House of Commons look like if seats matched each party's share of the national vote? This project processes Elections Canada's poll-by-poll results for all 338 ridings and compares the real first-past-the-post (FPTP) outcome with a proportional one.

**Stack:** Python · pandas · matplotlib

![Actual seats vs proportional seats](seats_comparison.png)

## Findings

| Party | Vote share | FPTP seats | Proportional seats | Difference |
|---|---:|---:|---:|---:|
| Conservative | 33.7% | 119 | 114 | +5 |
| Liberal | 32.6% | 160 | 110 | **+50** |
| NDP | 17.8% | 25 | 60 | **−35** |
| Bloc Québécois | 7.6% | 32 | 26 | +6 |
| People's Party | 4.9% | 0 | 17 | −17 |
| Green | 2.3% | 2 | 8 | −6 |
| Free Party, Maverick, Independent | 0.2–0.3% each | 0 | 1 each | −1 each |

- The Conservatives won the most votes, but the Liberals won 41 more seats.
- Under FPTP, the Liberals got 47% of the seats with 33% of the vote. Under a proportional system they would have 110 seats, and no party would come close to a 170-seat majority.
- Parties with spread-out support lose the most. The NDP and the People's Party would gain 52 seats between them.

## How it works

1. Load 338 district CSVs (one per riding) into one pandas DataFrame.
2. Sum candidate votes by party nationally.
3. Count FPTP seats from the "elected candidate" flag in each riding.
4. Allocate 338 seats by national vote share with the **largest remainder (Hare) method**, so the total always equals 338.
5. Print a comparison table, the top 10 ridings by votes cast, and save the chart.

## Run it

```bash
git clone https://github.com/ratantejmadan/proportional-voting-canada.git
cd proportional-voting-canada
pip install -r requirements.txt
python main.py
```

## Data

Poll-by-poll results for the 44th general election (September 20, 2021), published by Elections Canada. The files are in `results/`, one CSV per electoral district.

This is a simple national-list model. Real proportional systems (MMP, STV, regional lists) use thresholds and regional seat pools, and voters might vote differently under them.
