"""
business logic for the consumer_only service
gets: raw message dict from kafka
gives: processed data dict ready to be written to the databases
"""

import pandas as pd


def process_message(raw_message):
    # convert the raw kafka message dict into a pandas dataframe for processing
    dataframe = pd.DataFrame([raw_message])

    # --- add your transformation logic here ---
    # example: dataframe["score"] = dataframe["score"].round(2)
    # example: dataframe["status"] = dataframe["status"].str.upper()

    # convert the single processed row back to a plain python dict
    processed = dataframe.iloc[0].to_dict()
    return processed


def build_collection_1_doc(processed_data):
    # build the mongo collection_1 document from the processed message
    return {
        "record_id": processed_data.get("record_id", ""),
        "name":      processed_data.get("name", ""),
        "email":     processed_data.get("email", ""),
        "status":    processed_data.get("status", "active"),
        "score":     processed_data.get("score", 0.0),
        "is_active": processed_data.get("is_active", True),
        "created_at": processed_data.get("created_at", ""),
        "tags":      processed_data.get("tags", [])
    }


def build_collection_2_doc(processed_data):
    # build the mongo collection_2 document from the processed message
    return {
        "record_id":       processed_data.get("sub_record_id", ""),
        "collection_1_id": processed_data.get("record_id", ""),
        "description":     processed_data.get("description", ""),
        "value":           processed_data.get("value", 0.0),
        "category":        processed_data.get("category", ""),
        "processed_at":    processed_data.get("processed_at", "")
    }


def to_dataframe(list_of_dicts):
    # convert a list of dicts (e.g. rows from a db query) into a pandas dataframe
    return pd.DataFrame(list_of_dicts)


def from_dataframe(dataframe):
    # convert a pandas dataframe back to a list of plain python dicts
    return dataframe.to_dict(orient="records")
