"""
business logic for the producer_only service
gets: raw data rows from the databases
gives: processed event dicts ready to be published to kafka
"""

import pandas as pd


def process_rows(list_of_rows, column_names):
    # convert raw db rows (tuples) into a pandas dataframe with named columns
    dataframe = pd.DataFrame(list_of_rows, columns=column_names)

    # --- add your transformation logic here ---
    # example: dataframe["score"] = dataframe["score"].fillna(0.0)
    # example: dataframe = dataframe[dataframe["is_active"] == True]

    return dataframe


def build_kafka_event(processed_row):
    # build a kafka event dict from a single processed row dict
    return {
        "record_id":  processed_row.get("record_id", ""),
        "name":       processed_row.get("name", ""),
        "email":      processed_row.get("email", ""),
        "status":     processed_row.get("status", "active"),
        "score":      processed_row.get("score", 0.0),
        "is_active":  processed_row.get("is_active", True),
        "created_at": processed_row.get("created_at", ""),
        "source":     "producer_only"
    }


def to_dataframe(list_of_dicts):
    # convert a list of dicts into a pandas dataframe
    return pd.DataFrame(list_of_dicts)


def from_dataframe(dataframe):
    # convert a dataframe back to a list of plain python dicts
    return dataframe.to_dict(orient="records")
