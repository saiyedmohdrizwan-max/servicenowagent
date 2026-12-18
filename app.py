import os
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel

st.set_page_config(
    page_title="ServiceNow AI Description Generator",
    page_icon="🛠️",
    layout="centered",
)

def get_secret(name: str):
    """Read a secret from Streamlit Cloud secrets or local environment."""
    try:
        value = st.secrets.get(name)
        if value:
            return value
    except Exception:
        pass
    return os.getenv(name)

def require_access():
    """Simple shared-password gate. Set APP_PASSWORD in deployment secrets."""
    app_password = get_secret("APP_PASSWORD")
    if not app_password:
        st.error("App access is not configured. Add APP_PASSWORD to your app secrets.")
        st.stop()

    if st.session_state.get("authenticated"):
        return

    st.title("🔐 Private access")
    entered = st.text_input("Enter the access password", type="password")
    if st.button("Continue", type="primary", use_container_width=True):
        if entered == app_password:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password. Please try again.")
    st.stop()

require_access()

api_key = get_secret("OPENAI_API_KEY")
if not api_key:
    st.error("OpenAI API key is missing. Add OPENAI_API_KEY to your app secrets.")
    st.stop()

st.title("🛠️ ServiceNow AI Description Generator")
st.caption("Turn a short issue summary into a clear ServiceNow ticket summary and description.")

@st.cache_resource
def build_chain(key: str):
    model = ChatOpenAI(
        model="gpt-5.4-mini",
        temperature=0,
        api_key=key,
    )
    parser = StrOutputParser()

    partial_prompt = ChatPromptTemplate.from_messages([
        ("system", "Write a concise one-line summary for a ServiceNow incident ticket. Do not add information that the user did not provide."),
        ("human", "{topic}"),
    ])

    full_prompt = ChatPromptTemplate.from_messages([
        ("system", "Write a clear, detailed paragraph for the description/body of a ServiceNow incident ticket. Include the issue and its impact only when supported by the user's input. Do not invent troubleshooting steps or facts."),
        ("human", "{topic}"),
    ])

    return RunnableParallel(
        partial=partial_prompt | model | parser,
        full=full_prompt | model | parser,
    )

with st.form("ticket_form"):
    topic = st.text_area(
        "Describe the issue",
        placeholder="Example: A user cannot connect to the corporate VPN after changing their password.",
        height=150,
    )
    submitted = st.form_submit_button("Generate descriptions", type="primary", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("Please enter a ticket topic first.")
    else:
        try:
            with st.spinner("Generating both descriptions..."):
                result = build_chain(api_key).invoke({"topic": topic.strip()})

            st.success("Your ServiceNow descriptions are ready.")

            st.subheader("One-Line Summary")
            st.text_area(
                "Copy the summary",
                value=result["partial"],
                height=90,
                key="summary_output",
            )
            st.subheader("Full Description")
            st.text_area(
                "Copy the full description",
                value=result["full"],
                height=190,
                key="full_output",
            )

            st.download_button(
                "Download both descriptions",
                data=(
                    "ONE-LINE SUMMARY\n"
                    + result["partial"]
                    + "\n\nFULL DESCRIPTION\n"
                    + result["full"]
                ),
                file_name="servicenow_ticket_description.txt",
                mime="text/plain",
                use_container_width=True,
            )
        except Exception as exc:
            st.error("The request could not be completed. Check your API key, model access, and deployment logs.")
            st.caption(f"Technical detail: {exc}")

with st.sidebar:
    st.header("About")
    st.write("This app uses LangChain's RunnableParallel to generate a short summary and a detailed ticket description at the same time.")
    if st.button("Log out", use_container_width=True):
        st.session_state.pop("authenticated", None)
        st.rerun()
