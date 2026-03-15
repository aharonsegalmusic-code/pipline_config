"""
business logic for the streamlit_dashboard service
gets: raw data lists from dal.py
gives: pandas dataframes ready for streamlit display
"""

import pandas as pd


def mongo_docs_to_df(list_of_dicts):
    # convert a list of mongo documents to a pandas dataframe
    if not list_of_dicts:
        return pd.DataFrame()
    return pd.DataFrame(list_of_dicts)


def mysql_rows_to_df(rows, column_names):
    # convert raw mysql tuples into a pandas dataframe with named columns
    if not rows:
        return pd.DataFrame(columns=column_names)
    return pd.DataFrame(rows, columns=column_names)


def es_hits_to_df(list_of_sources):
    # convert elasticsearch _source dicts to a pandas dataframe
    if not list_of_sources:
        return pd.DataFrame()
    return pd.DataFrame(list_of_sources)


def from_dataframe(dataframe):
    # convert a dataframe back to a list of plain python dicts
    return dataframe.to_dict(orient="records")
