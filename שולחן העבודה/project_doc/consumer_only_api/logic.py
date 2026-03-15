"""
business logic for the consumer_only_api service
gets: raw data from databases or request bodies
gives: processed data dicts ready to be returned by the api or written to databases
"""

import pandas as pd


def process_records(list_of_dicts):
    # convert records to a dataframe, apply transformations, return as list of dicts
    dataframe = pd.DataFrame(list_of_dicts)
    if dataframe.empty:
        return []

    # --- add your transformation logic here ---

    return dataframe.to_dict(orient="records")


def to_dataframe(list_of_dicts):
    return pd.DataFrame(list_of_dicts)


def from_dataframe(dataframe):
    return dataframe.to_dict(orient="records")
