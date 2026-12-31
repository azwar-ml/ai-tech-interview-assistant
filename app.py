import streamlit as st

from views import ui

st.set_page_config(
    page_title="Tech Coach",
    page_icon=":material/school:",
    layout="wide",
)

pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/prepare.py", title="Prepare"),
    st.Page("views/interview.py", title="Interview"),
    st.Page("views/results.py", title="Results"),
    st.Page("views/settings.py", title="Settings"),
]

page = st.navigation(pages, position="top")
ui.apply_style()
page.run()
