import pandas as pd

from src.legislative_data_insights.data_analysis.get_insights import DataInsights
from tests.utils import load_legislative_data


class StubReader:
    def __init__(self) -> None:
        self._data = load_legislative_data()

    def get_legislators_table(self) -> pd.DataFrame:
        return self._data.legislators.copy()

    def get_vote_results_table(self) -> pd.DataFrame:
        return self._data.vote_results.copy()

    @staticmethod
    def get_legislative_data():
        data = load_legislative_data()
        return data


def test_get_legislator_vote_summary_uses_expected_counts() -> None:
    insights = DataInsights(False)
    insights.reader = StubReader()

    result = insights.get_legislator_vote_summary().copy()
    if result.columns.name:
        result.columns.name = None
    result = result.reset_index(drop=True)

    expected = pd.DataFrame(
        [
            {"id": 201, "name": "Legislator A", "num_supported_bills": 1, "num_opposed_bills": 0},
            {"id": 202, "name": "Legislator B", "num_supported_bills": 0, "num_opposed_bills": 1},
            {"id": 203, "name": "Legislator C", "num_supported_bills": 1, "num_opposed_bills": 0},
        ]
    )
    pd.testing.assert_frame_equal(result, expected)


def test_get_bills_vote_summary_uses_expected_counts() -> None:
    insights = DataInsights(False)
    insights.reader = StubReader()

    result = insights.get_bills_vote_summary().reset_index(drop=True)
    if result.columns.name:
        result.columns.name = None
    result = result.reset_index(drop=True)
    expected = pd.DataFrame(
        [
            {
                "id": 1,
                "title": "Bill A",
                "supporter_count": 1,
                "opposer_count": 1,
                "primary_sponsor": "Legislator A",
            },
            {
                "id": 2,
                "title": "Bill B",
                "supporter_count": 1,
                "opposer_count": 0,
                "primary_sponsor": "Legislator B",
            },
            {
                "id": 3,
                "title": "Bill C",
                "supporter_count": 0,
                "opposer_count": 0,
                "primary_sponsor": "Legislator A",
            },
        ]
    )
    pd.testing.assert_frame_equal(result.reset_index(drop=True), expected)

