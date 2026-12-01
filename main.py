"""
Compare Canada's 2021 federal election result under first-past-the-post (FPTP)
with a purely proportional allocation of the 338 House of Commons seats.

Input:  Elections Canada poll-by-poll results, one CSV per electoral district,
        in ./results
Output: summary tables printed to stdout and seats_comparison.png
"""

import glob
import os

import matplotlib.pyplot as plt
import pandas as pd

RESULTS_DIR = "./results"
CHART_PATH = "seats_comparison.png"
TOTAL_SEATS = 338

# Column names in the Elections Canada files (bilingual headers)
DISTRICT = "Electoral District Number/Numéro de circonscription"
PARTY = "Political Affiliation Name_English/Appartenance politique_Anglais"
VOTES = "Candidate Poll Votes Count/Votes du candidat pour le bureau"
ELECTED = "Elected Candidate Indicator/Indicateur du candidat élu"


def load_results(folder: str) -> pd.DataFrame:
    """Load every district CSV in the folder into one DataFrame."""
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    if not files:
        raise FileNotFoundError(f"No CSV files found in {folder}")
    return pd.concat((pd.read_csv(f) for f in files), ignore_index=True)


def actual_seats(df: pd.DataFrame) -> pd.Series:
    """Seats each party actually won under FPTP (one winner per district)."""
    winners = df[df[ELECTED] == "Y"].drop_duplicates(DISTRICT)
    return winners[PARTY].value_counts()


def proportional_seats(votes: pd.Series, seats: int) -> pd.Series:
    """
    Allocate seats in proportion to national vote share using the
    largest remainder (Hare) method, so the total is always exactly `seats`.
    """
    quotas = votes / votes.sum() * seats
    allocated = quotas.astype(int)
    remaining = seats - allocated.sum()
    remainders = (quotas - allocated).sort_values(ascending=False)
    allocated[remainders.index[:remaining]] += 1
    return allocated[allocated > 0].sort_values(ascending=False)


def plot_comparison(table: pd.DataFrame, path: str) -> None:
    """Grouped bar chart: actual FPTP seats vs proportional seats."""
    ax = table[["FPTP seats", "Proportional seats"]].plot.bar(
        figsize=(10, 5.5), width=0.75, color=["#4C72B0", "#DD8452"]
    )
    ax.set_title("2021 Canadian federal election: actual seats vs proportional seats")
    ax.set_ylabel(f"Seats (of {TOTAL_SEATS})")
    ax.set_xlabel("")
    majority = TOTAL_SEATS // 2 + 1
    ax.axhline(majority, color="grey", linestyle="--", linewidth=1)
    ax.text(len(table) - 0.5, majority + 3, f"majority ({majority})",
            ha="right", color="grey", fontsize=9)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    print(f"\nChart saved to {path}")


def main() -> None:
    df = load_results(RESULTS_DIR)

    votes = df.groupby(PARTY)[VOTES].sum().sort_values(ascending=False)
    fptp = actual_seats(df)
    pr = proportional_seats(votes, TOTAL_SEATS)

    print(f"Districts loaded: {df[DISTRICT].nunique()}")
    print(f"Total valid votes: {votes.sum():,}\n")

    table = pd.DataFrame({
        "Votes": votes,
        "Vote share %": (votes / votes.sum() * 100).round(1),
        "FPTP seats": fptp,
        "Proportional seats": pr,
    }).fillna(0)
    table[["FPTP seats", "Proportional seats"]] = (
        table[["FPTP seats", "Proportional seats"]].astype(int)
    )
    table = table[(table["FPTP seats"] > 0) | (table["Proportional seats"] > 0)]
    table["Difference"] = table["FPTP seats"] - table["Proportional seats"]
    table = table.sort_values("Votes", ascending=False)
    table.index.name = "Party"
    print(table.to_string())

    turnout = df.groupby(DISTRICT)[VOTES].sum().nlargest(10)
    turnout.index.name = "District"
    print("\nTop 10 districts by votes cast:")
    print(turnout.to_string())

    plot_comparison(table, CHART_PATH)


if __name__ == "__main__":
    main()
