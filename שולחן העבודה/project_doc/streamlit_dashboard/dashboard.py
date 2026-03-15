"""
streamlit data dashboard for the kafka pipeline project
gets: data from mongo, mysql, and elasticsearch via dal.py
gives: interactive tables, metrics, and charts in the browser
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd

from streamlit_dashboard_config import StreamlitDashboardConfig
from connections import StreamlitDashboardConnections
from shared.logger import Logger
from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING
import dal
import logic


# -----------------------------------------------------------------------
# page config — must be the very first streamlit call
# -----------------------------------------------------------------------
st.set_page_config(
    page_title="pipeline dashboard",
    page_icon="📊",
    layout="wide"
)


# -----------------------------------------------------------------------
# wiring — cached so it only runs once per session
# -----------------------------------------------------------------------
@st.cache_resource
def get_connections():
    config = StreamlitDashboardConfig()
    logger = Logger.get_logger(
        name="streamlit-dashboard",
        es_host=config.ES_HOST,
        log_index=config.LOG_INDEX
    )
    connections = StreamlitDashboardConnections(config)
    connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
    connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)
    return config, connections, logger


config, connections, logger = get_connections()

mongo_col_1 = connections.mongo_client.collection("collection_1")
mongo_col_2 = connections.mongo_client.collection("collection_2")
mysql_client = connections.mysql_client
es_client    = connections.es_client


# -----------------------------------------------------------------------
# sidebar navigation
# -----------------------------------------------------------------------
st.sidebar.title("pipeline dashboard")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "view",
    ["overview", "mongodb", "mysql", "elasticsearch", "logs"]
)

st.sidebar.markdown("---")
st.sidebar.caption("databases")
st.sidebar.caption(f"mongo db: {config.MONGO_DB}")
st.sidebar.caption(f"mysql db: {config.MYSQL_DATABASE}")
st.sidebar.caption(f"es index 1: {config.ES_INDEX_1}")
st.sidebar.caption(f"es index 2: {config.ES_INDEX_2}")


# -----------------------------------------------------------------------
# helper — check connection status
# -----------------------------------------------------------------------
def check_connections():
    statuses = {}

    try:
        connections.mongo_client.client.admin.command("ping")
        statuses["mongo"] = "ok"
    except Exception as error:
        statuses["mongo"] = f"error: {error}"

    try:
        mysql_client.fetch_all("SELECT 1")
        statuses["mysql"] = "ok"
    except Exception as error:
        statuses["mysql"] = f"error: {error}"

    try:
        es_client.client.info()
        statuses["elastic"] = "ok"
    except Exception as error:
        statuses["elastic"] = f"error: {error}"

    return statuses


# -----------------------------------------------------------------------
# page: overview
# -----------------------------------------------------------------------
if page == "overview":
    st.title("system overview")
    st.markdown("connection status and record counts across all databases.")
    st.markdown("---")

    # connection status
    st.subheader("connection status")
    statuses = check_connections()

    col_mongo, col_mysql, col_elastic = st.columns(3)

    with col_mongo:
        if statuses["mongo"] == "ok":
            st.success("mongodb connected")
        else:
            st.error(f"mongodb: {statuses['mongo']}")

    with col_mysql:
        if statuses["mysql"] == "ok":
            st.success("mysql connected")
        else:
            st.error(f"mysql: {statuses['mysql']}")

    with col_elastic:
        if statuses["elastic"] == "ok":
            st.success("elasticsearch connected")
        else:
            st.error(f"elasticsearch: {statuses['elastic']}")

    st.markdown("---")

    # record counts
    st.subheader("record counts")

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        count = dal.count_collection_1(mongo_col_1)
        st.metric("mongo collection_1", count)

    with col2:
        count = dal.count_collection_2(mongo_col_2)
        st.metric("mongo collection_2", count)

    with col3:
        count = dal.count_table_1(mysql_client)
        st.metric("mysql table_1", count)

    with col4:
        count = dal.count_table_2(mysql_client)
        st.metric("mysql table_2", count)

    with col5:
        count = dal.count_index(es_client, config.ES_INDEX_1)
        st.metric("es test_index_1", count)

    with col6:
        count = dal.count_index(es_client, config.ES_INDEX_2)
        st.metric("es test_index_2", count)

    st.markdown("---")

    # mysql summary stats
    st.subheader("mysql summary")
    col_avg, col_empty = st.columns([1, 3])

    with col_avg:
        avg_score = dal.get_avg_score(mysql_client)
        st.metric("avg score (table_1)", avg_score)

    col_status, col_category = st.columns(2)

    with col_status:
        st.markdown("**records by status**")
        status_rows = dal.get_status_counts(mysql_client)
        if status_rows:
            status_df = logic.mysql_rows_to_df(status_rows, ["status", "count"])
            st.dataframe(status_df, use_container_width=True, hide_index=True)
        else:
            st.info("no data yet")

    with col_category:
        st.markdown("**records by category**")
        category_rows = dal.get_category_counts(mysql_client)
        if category_rows:
            category_df = logic.mysql_rows_to_df(category_rows, ["category", "count"])
            st.dataframe(category_df, use_container_width=True, hide_index=True)
        else:
            st.info("no data yet")


# -----------------------------------------------------------------------
# page: mongodb
# -----------------------------------------------------------------------
elif page == "mongodb":
    st.title("mongodb")
    st.caption(f"database: {config.MONGO_DB}")
    st.markdown("---")

    tab1, tab2 = st.tabs(["collection_1", "collection_2"])

    with tab1:
        st.subheader("collection_1")

        col_count, col_refresh = st.columns([1, 5])
        with col_count:
            st.metric("total documents", dal.count_collection_1(mongo_col_1))

        docs = dal.get_all_collection_1(mongo_col_1)
        collection_1_df = logic.mongo_docs_to_df(docs)

        if collection_1_df.empty:
            st.info("collection_1 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(collection_1_df, use_container_width=True, hide_index=True)

            # --- add your charts here when data is available ---
            # example: st.bar_chart(collection_1_df[["score"]])

    with tab2:
        st.subheader("collection_2")

        col_count, col_refresh = st.columns([1, 5])
        with col_count:
            st.metric("total documents", dal.count_collection_2(mongo_col_2))

        docs = dal.get_all_collection_2(mongo_col_2)
        collection_2_df = logic.mongo_docs_to_df(docs)

        if collection_2_df.empty:
            st.info("collection_2 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(collection_2_df, use_container_width=True, hide_index=True)


# -----------------------------------------------------------------------
# page: mysql
# -----------------------------------------------------------------------
elif page == "mysql":
    st.title("mysql")
    st.caption(f"database: {config.MYSQL_DATABASE}")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["table_1", "table_2", "joined view"])

    table_1_columns = ["id", "record_id", "name", "email", "status", "score", "is_active", "created_at"]
    table_2_columns = ["id", "record_id", "table_1_id", "description", "value", "category", "processed_at"]
    joined_columns  = ["record_id", "name", "email", "description", "value", "category", "processed_at"]

    with tab1:
        st.subheader("table_1")
        st.metric("total rows", dal.count_table_1(mysql_client))

        rows = dal.get_all_table_1(mysql_client)
        table_1_df = logic.mysql_rows_to_df(rows, table_1_columns)

        if table_1_df.empty:
            st.info("table_1 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(table_1_df, use_container_width=True, hide_index=True)

            # --- add your charts here when data is available ---
            # example: st.bar_chart(table_1_df[["score"]])

    with tab2:
        st.subheader("table_2")
        st.metric("total rows", dal.count_table_2(mysql_client))

        rows = dal.get_all_table_2(mysql_client)
        table_2_df = logic.mysql_rows_to_df(rows, table_2_columns)

        if table_2_df.empty:
            st.info("table_2 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(table_2_df, use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("table_2 joined with table_1")
        st.caption("join on table_2.table_1_id = table_1.id")

        rows = dal.get_table_2_joined(mysql_client)
        joined_df = logic.mysql_rows_to_df(rows, joined_columns)

        if joined_df.empty:
            st.info("no joined data yet — table_2 must have rows linked to table_1")
        else:
            st.dataframe(joined_df, use_container_width=True, hide_index=True)


# -----------------------------------------------------------------------
# page: elasticsearch
# -----------------------------------------------------------------------
elif page == "elasticsearch":
    st.title("elasticsearch")
    st.caption(f"host: {config.ES_HOST}")
    st.markdown("---")

    tab1, tab2 = st.tabs(["test_index_1", "test_index_2"])

    with tab1:
        st.subheader("test_index_1")
        st.metric("total documents", dal.count_index(es_client, config.ES_INDEX_1))

        hits = dal.get_all_index_1(es_client, config.ES_INDEX_1)
        index_1_df = logic.es_hits_to_df(hits)

        if index_1_df.empty:
            st.info("test_index_1 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(index_1_df, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("test_index_2")
        st.metric("total documents", dal.count_index(es_client, config.ES_INDEX_2))

        hits = dal.get_all_index_2(es_client, config.ES_INDEX_2)
        index_2_df = logic.es_hits_to_df(hits)

        if index_2_df.empty:
            st.info("test_index_2 is empty — send some messages through the pipeline to see data here")
        else:
            st.dataframe(index_2_df, use_container_width=True, hide_index=True)


# -----------------------------------------------------------------------
# page: logs
# -----------------------------------------------------------------------
elif page == "logs":
    st.title("system logs")
    st.caption(f"index: {config.LOG_INDEX}  (last 50 entries)")
    st.markdown("---")

    col_level, col_empty = st.columns([1, 4])
    with col_level:
        level_filter = st.selectbox("filter by level", ["all", "INFO", "WARNING", "ERROR"])

    logs = dal.get_all_logs(es_client, config.LOG_INDEX, size=50)
    logs_df = logic.es_hits_to_df(logs)

    if logs_df.empty:
        st.info("no logs yet — logs appear here once services start running")
    else:
        if level_filter != "all" and "level" in logs_df.columns:
            logs_df = logs_df[logs_df["level"] == level_filter]

        if "timestamp" in logs_df.columns:
            # show newest first
            logs_df = logs_df.sort_values("timestamp", ascending=False)

        if logs_df.empty:
            st.info(f"no {level_filter} logs found")
        else:
            st.dataframe(logs_df, use_container_width=True, hide_index=True)
