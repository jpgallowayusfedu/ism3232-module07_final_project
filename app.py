# app.py
# Author: Jaden Galloway

import streamlit as st

from agent import SupportChatbot
from database import (
    all_packages,
    approve_request,
    create_tables,
    reject_request,
    status_report,
    update_package_price,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import JadeToursTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model selected in the sidebar."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()

    return FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )


def show(text):
    """Display text without treating dollar signs as math."""
    st.markdown(text.replace("$", "\\$"))


st.set_page_config(
    page_title="Jade Tours",
    page_icon=":airplane:",
    layout="wide",
)

create_tables(DB_FILE)

st.title("Jade Tours")

choice = st.sidebar.radio(
    "Model",
    [COURSE_MODEL, KEYWORDS_ONLY],
)

st.sidebar.caption(
    "If Ollama is unavailable, the keyword rules answer instead. "
    "Keyword mode can recognize common travel requests."
)

if "bot" not in st.session_state:
    tools = JadeToursTools(DB_FILE)

    st.session_state.bot = SupportChatbot(
        "Jade",
        INSTRUCTIONS,
        tools,
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    st.subheader("Chat with Jade")

    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask Jade about destinations, packages, or itinerary changes"
    )

    if user_message:
        with st.spinner("Jade is thinking..."):
            bot.respond(user_message)

        st.rerun()

with staff_tab:
    st.subheader("Staff Dashboard")

    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")

    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]

        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['package_id']} to {request['new_value']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            approve_request(DB_FILE, number)

            st.session_state.notice = f"Change request {number} was approve."

            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            reject_request(DB_FILE, number)

            st.session_state.notice = f"Change request {number} was rejected."

            st.rerun()

    st.subheader("Travel Packages")

    packages = all_packages(DB_FILE)
    st.dataframe(packages, use_container_width=True)

    st.subheader("Packages by Season")

    report = status_report(DB_FILE)
    st.dataframe(report, use_container_width=True)

    st.subheader("Update a Package Price")

    if packages:
        package_ids = [package["package_id"] for package in packages]

        selected_id = st.selectbox(
            "Select a package",
            package_ids,
        )

        selected_package = next(
            package for package in packages if package["package_id"] == selected_id
        )

        with st.form("package_price_form"):
            new_price = st.number_input(
                "New package price",
                min_value=0.0,
                value=float(selected_package["price"]),
                step=0.01,
                format="%.2f",
            )

            submitted = st.form_submit_button("Save price")

            if submitted:
                update_package_price(
                    DB_FILE,
                    selected_id,
                    float(new_price),
                )

                st.session_state.notice = f"{selected_id} now costs ${new_price:,.2f}."

                st.rerun()
    else:
        st.write("There are no travel packages to edit yet.")
