from src.legislative_data_insights.etl.readers import Reader
from src.legislative_data_insights.etl.writers import Writer

from src.legislative_data_insights.validation.validate import DataValidator

class DataInsights:
    def __init__(self) -> None:
        self.reader = Reader()
        self.writer = Writer()
        self.validate_data = True
        self.data_validator = DataValidator()

    def get_legislator_vote_summary(self) -> None:
        legislators = self.reader.get_legislators_table()
        vote_results = self.reader.get_vote_results_table()

        if self.validate_data:
            self.data_validator.validate_legislators(legislators)
            self.data_validator.validate_vote_results(vote_results)
            self.data_validator.validate_vote_results_relation_with_legislators(vote_results, legislators)
            errors_found = self.data_validator.save_validation_report()
            if errors_found:
                raise Exception("Validation Error")

        vote_results.drop(columns=['id'], inplace=True)
        vote_results.rename(columns={'legislator_id': 'id'}, inplace=True)
        complete_summary = legislators.merge(vote_results, on="id", how="outer")
        complete_summary["vote_type"] = complete_summary["vote_type"].fillna(-1)
        legislators_vote_count = complete_summary.groupby(
            by=["id", "name", "vote_type"]
        ).size().unstack(fill_value=0).reset_index()
        if -1 in legislators_vote_count.columns:
            legislators_vote_count.drop(columns=[-1], inplace=True)
        legislators_vote_count.rename(columns={1: "num_supported_bills", 2: "num_opposed_bills"}, inplace=True)

        self.writer.save_output_table("legislators-support-oppose-count", legislators_vote_count)

    def get_bills_vote_summary(self) -> None:
        data = self.reader.get_legislative_data()

        if self.validate_data:
            self.data_validator.run_legislative_data_validations(data)
            errors_found = self.data_validator.save_validation_report()
            if errors_found:
                raise Exception("Validation Error")

        data.vote_results.drop(columns=["id"], inplace=True)
        data.votes.rename(columns={'id': 'vote_id'}, inplace=True)
        data.votes.rename(columns={"bill_id": "id"}, inplace=True)

        complete_summary = data.bills.merge(data.votes, on="id", how="outer")
        complete_summary = complete_summary.merge(data.vote_results, on="vote_id", how="outer")
        complete_summary["vote_type"] = complete_summary["vote_type"].fillna(-1)
        bills_vote_count = complete_summary.groupby(
            by=["id", "title", "sponsor_id", "vote_type"]
        ).size().unstack(fill_value=0).reset_index()
        if -1 in bills_vote_count.columns:
            bills_vote_count.drop(columns=[-1], inplace=True)

        data.legislators.rename(columns={"id": "sponsor_id"}, inplace=True)
        bills_vote_count = bills_vote_count.merge(data.legislators, on="sponsor_id", how="left")
        bills_vote_count.rename(
            columns={1: "supporter_count", 2: "opposer_count", "name": "primary_sponsor"},
            inplace=True
        )
        bills_vote_count.drop(columns=["sponsor_id"], inplace=True)

        self.writer.save_output_table("bills", bills_vote_count)


if __name__ == "__main__":
    d = DataInsights()
    d.get_bills_vote_summary()

