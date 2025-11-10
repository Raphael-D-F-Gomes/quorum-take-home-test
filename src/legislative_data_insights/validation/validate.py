from typing import Any, Dict, List, Set

import pandas as pd

from ..etl.readers import LegislativeData
from ..etl.writers import Writer
from .data_models import (
    BILLS_MODEL,
    LEGISLATORS_MODEL,
    VOTES_MODEL,
    VOTE_RESULTS_MODEL,
    TablesRelationship
)


class DataValidator:
    def __init__(self) -> None:
        self.validation_records: Dict[str, List[Any]] = {
            "Table": [],
            "Column": [],
            "Value": [],
            "Type": [],
            "Message": [],
            "Severity": [],
            "Action": [],
        }
        self.errors_found = False

    def run_legislative_data_validations(self, data: LegislativeData) -> None:
        self.validate_bills(data.bills)
        self.validate_legislators(data.legislators)
        self.validate_votes(data.votes)
        self.validate_vote_results(data.vote_results)
        if not self.errors_found:
            self.validate_bills_relationship(data.bills, data.legislators)
            self.validate_votes_relationship(data.votes, data.bills)
            self.validate_vote_results_relation_with_legislators(data.vote_results, data.legislators)
            self.validate_vote_results_relation_with_votes(data.vote_results, data.votes)

    def save_validation_report(self) -> bool:
        if self.errors_found:
            print("Input data has errors, verify the validation report.")
        validation_report = pd.DataFrame(self.validation_records)
        Writer().save_output_table("validation_report", validation_report)
        return self.errors_found

    def _validate_columns(self, *, actual_columns: Set[str], expected_columns: Set[str], table_name: str) -> None:
        missing = sorted(expected_columns - actual_columns)
        unexpected = sorted(actual_columns - expected_columns)
        if missing:
            self.validation_records["Table"].append(table_name)
            self.validation_records["Column"].append(pd.NA)
            self.validation_records["Value"].append(",".join(missing))
            self.validation_records["Type"].append("Missing Columns")
            self.validation_records["Message"].append(f"Missing columns: {', '.join(missing)}")
            self.validation_records["Severity"].append("Error")
            self.validation_records["Action"].append("Add required columns.")
            self.errors_found = True

        if unexpected:
            self.validation_records["Table"].append(table_name)
            self.validation_records["Column"].append(pd.NA)
            self.validation_records["Value"].append(",".join(unexpected))
            self.validation_records["Type"].append("Unexpected Columns")
            self.validation_records["Message"].append(f"Unexpected columns: {', '.join(missing)}")
            self.validation_records["Severity"].append("Warning")
            self.validation_records["Action"].append("Review columns against the data model.")

    def _validate_unique(self, table: pd.DataFrame, unique_value_columns: Set[str], table_name: str) -> None:

        for column in unique_value_columns.intersection(table.columns):
            duplicates = table[column][table[column].duplicated(keep=False)].dropna().unique()
            if duplicates.size > 0:
                preview = ", ".join(map(str, duplicates[:5]))
                self.validation_records["Table"].append(table_name)
                self.validation_records["Column"].append(column)
                self.validation_records["Value"].append(preview)
                self.validation_records["Type"].append("Duplicate Values")
                self.validation_records["Message"].append(f"Column {column} has duplicate values.")
                self.validation_records["Severity"].append("Error")
                self.validation_records["Action"].append("Ensure values are unique.")
                self.errors_found = True

    def _validate_integer_columns(self, table: pd.DataFrame, integer_columns: Set[str], table_name: str) -> None:
        for column in integer_columns.intersection(table.columns):
            numeric = pd.to_numeric(table[column], errors="coerce")
            if (numeric % 1 != 0).any():
                self.validation_records["Table"].append(table_name)
                self.validation_records["Column"].append(column)
                self.validation_records["Value"].append(pd.NA)
                self.validation_records["Type"].append("Wrong Type")
                self.validation_records["Message"].append(f"Column {column} has values with the wrong type.")
                self.validation_records["Severity"].append("Error")
                self.validation_records["Action"].append("Cleanse or cast the column values.")
                self.errors_found = True

    def _validate_allowed_values(self, table: pd.DataFrame, allowed: Dict[str, Set[str]], table_name: str) -> None:
        for column, values in allowed.items():
            if column not in table.columns:
                continue
            invalid = set(table[column].unique()) - set(values)
            if invalid:
                preview = str({int(invalid.pop()) for _ in range(min(len(invalid), 3))})
                self.validation_records["Table"].append(table_name)
                self.validation_records["Column"].append(column)
                self.validation_records["Value"].append(preview)
                self.validation_records["Type"].append("Invalid Value")
                self.validation_records["Message"].append(f"Column {column} has invalid values.")
                self.validation_records["Severity"].append("Error")
                self.validation_records["Action"].append("Cleanse or cast the column values.")
                self.errors_found = True

    def _validate_foreign_keys(
            self, tables_relationship: TablesRelationship,
            child_name: str,
            parent_name: str,
    ) -> None:
        parent_table = tables_relationship.parent_table
        child_table = tables_relationship.child_table
        parent_column = tables_relationship.parent_column
        child_column = tables_relationship.child_column

        referenced_values = set(child_table[child_column].unique())
        registered_values = set(parent_table[parent_column].unique())

        not_registered = set(referenced_values) - set(registered_values)
        if not_registered:
            preview = str({int(not_registered.pop()) for _ in range(min(len(not_registered), 3))})
            self.validation_records["Table"].append(child_name)
            self.validation_records["Column"].append(child_column)
            self.validation_records["Value"].append(preview)
            self.validation_records["Type"].append("Reference Without Register")
            self.validation_records["Message"].append(f"Column {child_name} has references without register.")
            self.validation_records["Severity"].append("Error")
            self.validation_records["Action"].append("Include register for references")
            self.errors_found = True

        not_referenced = set(registered_values) - set(referenced_values)
        if not_referenced:
            preview = str({int(not_referenced.pop()) for _ in range(min(len(not_referenced), 3))})
            self.validation_records["Table"].append(parent_name)
            self.validation_records["Column"].append(parent_column)
            self.validation_records["Value"].append(preview)
            self.validation_records["Type"].append("Register Without Reference")
            self.validation_records["Message"].append(f"Column {parent_column} has registers without reference.")
            self.validation_records["Severity"].append("Warning")
            self.validation_records["Action"].append("No Action Required")

    def validate_bills(self, table: pd.DataFrame) -> None:

        self._validate_columns(
            actual_columns=set(table.columns),
            expected_columns=BILLS_MODEL.required_columns,
            table_name=BILLS_MODEL.name,
        )
        self._validate_unique(
            table=table,
            unique_value_columns=BILLS_MODEL.unique_columns,
            table_name=BILLS_MODEL.name
        )
        self._validate_integer_columns(
            table=table,
            integer_columns=BILLS_MODEL.integer_columns,
            table_name=BILLS_MODEL.name,
        )

    def validate_legislators(self, table: pd.DataFrame) -> None:
        self._validate_columns(
            actual_columns=set(table.columns),
            expected_columns=LEGISLATORS_MODEL.required_columns,
            table_name=LEGISLATORS_MODEL.name,
        )
        self._validate_unique(
            table=table,
            unique_value_columns=LEGISLATORS_MODEL.unique_columns,
            table_name=LEGISLATORS_MODEL.name
        )
        self._validate_integer_columns(
            table=table,
            integer_columns=LEGISLATORS_MODEL.integer_columns,
            table_name=LEGISLATORS_MODEL.name,
        )

    def validate_votes(self, table: pd.DataFrame) -> None:
        self._validate_columns(
            actual_columns=set(table.columns),
            expected_columns=VOTES_MODEL.required_columns,
            table_name=VOTES_MODEL.name,
        )
        self._validate_unique(
            table=table,
            unique_value_columns=VOTES_MODEL.unique_columns,
            table_name=VOTES_MODEL.name
        )
        self._validate_integer_columns(
            table=table,
            integer_columns=VOTES_MODEL.integer_columns,
            table_name=VOTES_MODEL.name,
        )

    def validate_vote_results(self, table: pd.DataFrame) -> None:
        self._validate_columns(
            actual_columns=set(table.columns),
            expected_columns=VOTE_RESULTS_MODEL.required_columns,
            table_name=VOTE_RESULTS_MODEL.name,
        )
        self._validate_unique(
            table=table,
            unique_value_columns=VOTE_RESULTS_MODEL.unique_columns,
            table_name=VOTE_RESULTS_MODEL.name
        )
        self._validate_integer_columns(
            table=table,
            integer_columns=VOTE_RESULTS_MODEL.integer_columns,
            table_name=VOTE_RESULTS_MODEL.name,
        )
        self._validate_allowed_values(
            table=table,
            allowed=VOTE_RESULTS_MODEL.allowed_values,
            table_name=VOTE_RESULTS_MODEL.name,
        )

    def validate_bills_relationship(self, bills: pd.DataFrame, legislators: pd.DataFrame) -> None:
        relationship = TablesRelationship(
            parent_table=legislators,
            child_table=bills,
            parent_column="id",
            child_column="sponsor_id",
        )
        self._validate_foreign_keys(
            tables_relationship=relationship,
            parent_name=LEGISLATORS_MODEL.name,
            child_name=BILLS_MODEL.name,
        )

    def validate_votes_relationship(self, votes: pd.DataFrame, bills: pd.DataFrame) -> None:
        relationship = TablesRelationship(
            parent_table=bills,
            child_table=votes,
            parent_column="id",
            child_column="bill_id",
        )
        self._validate_foreign_keys(
            tables_relationship=relationship,
            parent_name=BILLS_MODEL.name,
            child_name=VOTES_MODEL.name,
        )

    def validate_vote_results_relation_with_legislators(
            self,
            vote_results: pd.DataFrame,
            legislators: pd.DataFrame,
    ) -> None:
        relationship = TablesRelationship(
            parent_table=legislators,
            child_table=vote_results,
            parent_column="id",
            child_column="legislator_id",
        )
        self._validate_foreign_keys(
            tables_relationship=relationship,
            parent_name=LEGISLATORS_MODEL.name,
            child_name=VOTE_RESULTS_MODEL.name,
        )

    def validate_vote_results_relation_with_votes(
            self,
            vote_results: pd.DataFrame,
            votes: pd.DataFrame
    ) -> None:
        relationship = TablesRelationship(
            parent_table=votes,
            child_table=vote_results,
            parent_column="id",
            child_column="vote_id",
        )
        self._validate_foreign_keys(
            tables_relationship=relationship,
            parent_name=VOTES_MODEL.name,
            child_name=VOTE_RESULTS_MODEL.name,
        )