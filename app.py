import streamlit as st

st.set_page_config(
    page_title="Tech Coach",
    page_icon=":material/school:",
    layout="wide",
)

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:"),
    st.Page("views/prepare.py", title="Prepare", icon=":material/menu_book:"),
    st.Page("views/interview.py", title="Interview", icon=":material/forum:"),
    st.Page("views/results.py", title="Results", icon=":material/bar_chart:"),
    st.Page(
        "views/question_bank.py",
        title="Question bank",
        icon=":material/library_books:",
    ),
    st.Page("views/settings.py", title="Settings", icon=":material/settings:"),
]

st.navigation(pages).run()