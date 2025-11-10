from pathlib import Path

import pandas as pd

from src.legislative_data_insights.etl.readers import LegislativeData


def load_legislative_data() -> LegislativeData:
    base_path = Path(__file__).parent / "data"
    bills = pd.read_csv(base_path / "bills.csv")
    legislators = pd.read_csv(base_path / "legislators.csv")
    votes = pd.read_csv(base_path / "votes.csv")
    vote_results = pd.read_csv(base_path / "vote_results.csv")
    return LegislativeData(
        bills=bills,
        legislators=legislators,
        votes=votes,
        vote_results=vote_results,
    )

