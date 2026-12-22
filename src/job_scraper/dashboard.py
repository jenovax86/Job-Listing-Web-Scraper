import streamlit as st
import pandas as pd
from st_aggrid import GridOptionsBuilder, AgGrid

from job_scraper.database.connection import Database
from job_scraper.database.repository import Repository

repository = Repository(Database())
jobs = pd.DataFrame(repository.list_jobs())
gb = GridOptionsBuilder.from_dataframe(jobs)
st.title("Jobvison job market")
st.set_page_config(
    page_title="Job Market Analyzer",
    layout="wide"
)
gb.configure_default_column(
    sortable=True,
    filter=True,
    resizable=True,
)

gb.configure_pagination(
    enabled=True,
    paginationPageSize=10,
)

grid_options = gb.build()

AgGrid(
    jobs,
    gridOptions=grid_options,
    theme="alpine",
    height=500,
    fit_columns_on_grid_load=True,
)