"""
business logic for the consumer_only_api service
gets: raw data rows from databases
gives: processed records ready for api response
"""

import pandas as pd


def process_records(list_of_dicts):
    dataframe = pd.DataFrame(list_of_dicts)
    if dataframe.empty:
        return []
    # --- add your transformation logic here ---
    return dataframe.to_dict(orient="records")


def to_dataframe(list_of_dicts):
    return pd.DataFrame(list_of_dicts)


def from_dataframe(dataframe):
    return dataframe.to_dict(orient="records")
