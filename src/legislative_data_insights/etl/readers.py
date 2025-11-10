import os
from dataclasses import dataclass

import pandas as pd


@dataclass
class LegislativeData:
    bills: pd.DataFrame
    legislators: pd.DataFrame
    votes: pd.DataFrame
    vote_results: pd.DataFrame


class Reader:
    def __init__(self) -> None:
        input_path = os.path.dirname(os.path.dirname(__file__))
        input_path = os.path.dirname(input_path)
        input_path = os.path.dirname(input_path)
        self.input_path = os.path.join(input_path, 'data', "input")

    def get_bills_table(self) -> pd.DataFrame:
        bills_path = os.path.join(self.input_path, 'bills.csv')
        bills_table = pd.read_csv(bills_path)
        return bills_table

    def get_legislators_table(self) -> pd.DataFrame:
        legislators_path = os.path.join(self.input_path, 'legislators.csv')
        legislators_table = pd.read_csv(legislators_path)
        return legislators_table

    def get_votes_table(self) -> pd.DataFrame:
        votes_path = os.path.join(self.input_path, 'votes.csv')
        votes_table = pd.read_csv(votes_path)
        return votes_table

    def get_vote_results_table(self) -> pd.DataFrame:
        vote_results_path = os.path.join(self.input_path, 'vote_results.csv')
        vote_results_table = pd.read_csv(vote_results_path)
        return vote_results_table

    def get_legislative_data(self) -> LegislativeData:
        return LegislativeData(
            bills=self.get_bills_table(),
            legislators=self.get_legislators_table(),
            votes=self.get_votes_table(),
            vote_results=self.get_vote_results_table(),
        )
