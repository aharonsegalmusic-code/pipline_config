"""
business logic for the producer_consumer_api service
gets: raw kafka messages or database records
gives: processed and enriched dicts ready for db writes and kafka publishing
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
