from src.legislative_data_insights.validation.validate import DataValidator
from tests.utils import load_legislative_data


def test_run_legislative_data_validations_without_issues():
    validator = DataValidator()
    data = load_legislative_data()
    validator.run_legislative_data_validations(data)
    assert "Error" not in validator.validation_records["Severity"]


def test_validate_bills_missing_column_records_error():
    validator = DataValidator()
    data = load_legislative_data()
    bills = data.bills.drop(columns=["title"])
    validator.validate_bills(bills)
    records = validator.validation_records
    assert records["Table"] == ["bills"]
    assert records["Type"] == ["Missing Columns"]
    assert records["Severity"] == ["Error"]


def test_validate_legislators_duplicate_ids_records_error():
    validator = DataValidator()
    data = load_legislative_data()
    legislators = data.legislators.copy()
    legislators.loc[1, "id"] = legislators.loc[0, "id"]
    validator.validate_legislators(legislators)
    records = validator.validation_records
    assert records["Table"] == ["legislators"]
    assert records["Column"] == ["id"]
    assert records["Value"] == ["201"]
    assert records["Type"] == ["Duplicate Values"]
    assert records["Severity"] == ["Error"]


def test_validate_vote_results_invalid_vote_type_records_error():
    validator = DataValidator()
    data = load_legislative_data()
    vote_results = data.vote_results.copy()
    vote_results.loc[0, "vote_type"] = "3"
    validator.validate_vote_results(vote_results)
    records = validator.validation_records
    assert records["Table"] == ["vote_results"]
    assert records["Column"] == ["vote_type"]
    assert records["Value"] == ["{3}"]
    assert records["Type"] == ["Invalid Value"]
    assert records["Severity"] == ["Error"]


def test_validate_vote_results_relationship_with():
    validator = DataValidator()
    data = load_legislative_data()
    data.legislators.loc[:, "id"] = 0
    data.votes.loc[:, "id"] = 0
    validator.validate_vote_results_relationship(data.vote_results, data.legislators, data.votes)
    records = validator.validation_records
    assert records["Table"] == ['vote_results', 'legislators', 'vote_results', 'votes']
    assert records["Type"] == [
        'Reference Without Register',
        'Register Without Reference',
        'Reference Without Register',
        'Register Without Reference',
    ]
    assert records["Value"] == ['{201, 202, 203}', '{0}', '{501, 502}', '{0}']
    assert records["Severity"] == ['Error', 'Warning', 'Error', 'Warning']
