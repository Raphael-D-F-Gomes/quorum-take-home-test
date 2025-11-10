from dataclasses import dataclass
from typing import Dict, Set, Optional, Any

import pandas as pd


@dataclass
class TablesRelationship:
    parent_table: pd.DataFrame
    child_table: pd.DataFrame
    parent_column: str
    child_column: str


@dataclass(frozen=True)
class TableModel:
    name: str
    required_columns: Set[str]
    unique_columns: Set[str]
    integer_columns: Set[str]
    allowed_values: Optional[Dict[str, Set[Any]]] = None


@dataclass(frozen=True)
class ForeignKeyRelation:
    table: str
    column: str
    referenced_table: str
    referenced_column: str


BILLS_MODEL = TableModel(
    name="bills",
    required_columns={"id", "title", "Primary Sponsor"},
    unique_columns={"id"},
    integer_columns={"id", "Primary Sponsor"},
)


LEGISLATORS_MODEL = TableModel(
    name="legislators",
    required_columns={"id", "name"},
    unique_columns={"id"},
    integer_columns={"id"},
)


VOTES_MODEL = TableModel(
    name="votes",
    required_columns={"id", "bill_id"},
    unique_columns={"id"},
    integer_columns={"id", "bill_id"},
)


VOTE_RESULTS_MODEL = TableModel(
    name="vote_results",
    required_columns={"id", "legislator_id", "vote_id", "vote_type"},
    unique_columns={"id"},
    integer_columns={"id", "legislator_id", "vote_id", "vote_type"},
    allowed_values={"vote_type": {1, 2}},
)
