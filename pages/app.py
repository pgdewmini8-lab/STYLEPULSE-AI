import streamlit as st

st.set_page_config(
    page_title="STYLEPULSE AI",
    page_icon="✨",
    layout="wide"
)

assistant_page = st.Page(
    "streamlit_app.py",
    title="AI Fashion Assistant",
    icon="✨",
    default=True
)

customer_page = st.Page(
    "pages/1_Customer_Portal.py",
    title="Customer Portal",
    icon="👗"
)

navigation = st.navigation(
    [assistant_page, customer_page]
)

navigation.run()
