import os
import pandas as pd


class Writer:
    def __init__(self) -> None:
        input_path = os.path.dirname(os.path.dirname(__file__))
        input_path = os.path.dirname(input_path)
        input_path = os.path.dirname(input_path)
        self.input_path = os.path.join(input_path, 'data', "output")

    def save_output_table(self, table_name: str, table: pd.DataFrame) -> None:
        table_path = os.path.join(self.input_path, f'{table_name}.csv')
        table.to_csv(table_path, index=False)
        print(f"Table {table_name} saved to {table_path}")