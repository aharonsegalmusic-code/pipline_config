"""
business logic for the producer_consumer service
gets: raw message dict from kafka
gives: processed and enriched event dict ready to be republished to the output topic
"""

import pandas as pd


def process_message(raw_message):
    # convert the raw kafka message to a dataframe for processing
    dataframe = pd.DataFrame([raw_message])

    # --- add your transformation and enrichment logic here ---
    # example: dataframe["score"] = dataframe["score"] * 1.1
    # example: dataframe["processed_by"] = "producer_consumer"

    processed = dataframe.iloc[0].to_dict()
    return processed


def build_output_event(processed_data):
    # build the event that will be published to the output kafka topic
    return {
        "record_id":    processed_data.get("record_id", ""),
        "name":         processed_data.get("name", ""),
        "email":        processed_data.get("email", ""),
        "status":       processed_data.get("status", "active"),
        "score":        processed_data.get("score", 0.0),
        "is_active":    processed_data.get("is_active", True),
        "description":  processed_data.get("description", ""),
        "value":        processed_data.get("value", 0.0),
        "category":     processed_data.get("category", "general"),
        "processed_at": processed_data.get("processed_at", ""),
        "source":       "producer_consumer"
    }


def build_collection_1_doc(processed_data):
    # build the mongo collection_1 document from the processed message
    return {
        "record_id":  processed_data.get("record_id", ""),
        "name":       processed_data.get("name", ""),
        "email":      processed_data.get("email", ""),
        "status":     processed_data.get("status", "active"),
        "score":      processed_data.get("score", 0.0),
        "is_active":  processed_data.get("is_active", True),
        "created_at": processed_data.get("created_at", ""),
        "tags":       processed_data.get("tags", [])
    }


def to_dataframe(list_of_dicts):
    # convert a list of dicts into a pandas dataframe
    return pd.DataFrame(list_of_dicts)


def from_dataframe(dataframe):
    # convert a dataframe back to a list of plain python dicts
    return dataframe.to_dict(orient="records")
