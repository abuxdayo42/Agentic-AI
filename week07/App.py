import requests
import streamlit as st

from intent_router import (
    CONFIDENCE_THRESHOLD,
    MODEL,
    OLLAMA_URL,
    classify_request,
    execute_handler,
    validate_route,
)

st.set_page_config(page_title="Student Support Router", page_icon="🎓")

EXAMPLES = [
    "I want to apply for admission in BSCS",
    "I cannot select courses on the registration portal",
    "When is the last date to pay my fee?",
    "Which courses have I completed and what is outstanding?",
    "hello",
]


def ollama_is_running() -> bool:
    try:
        requests.get(OLLAMA_URL.replace("/api/chat", ""), timeout=2)
        return True
    except requests.exceptions.RequestException:
        return False


def handle_query(query: str) -> dict:
    """Run the 3 steps: classify, validate, execute."""
    result = classify_request(query)

    if result is None:
        return {"status": "error", "raw": None}

    route = validate_route(result)

    if route is None:
        return {"status": "rejected", "raw": result}

    return {
        "status": "ok",
        "raw": result,
        "route": route,
        "response": execute_handler(route, query),
    }


def show_result(item: dict) -> None:
    if item["status"] == "error":
        st.error("Could not get an answer from the model. Is Ollama running?")
        return

    raw = item["raw"]

    if item["status"] == "rejected":
        st.warning(
            "Your request is unclear or could not be confidently "
            "classified. Please provide more details."
        )
    else:
        route = item["route"]
        col1, col2 = st.columns(2)
        col1.metric("Intent", route["intent"].title())
        col2.metric("Handler", route["handler"])
        st.progress(route["confidence"],
                    text=f"Confidence: {route['confidence']:.0%}")
        st.success(item["response"])

    with st.expander("Raw model output"):
        st.json(raw)


# ---------------- sidebar ----------------
with st.sidebar:
    st.header("System")
    st.write(f"**Model:** {MODEL}")
    st.write(f"**Confidence threshold:** {CONFIDENCE_THRESHOLD:.0%}")

    if ollama_is_running():
        st.success("Ollama is running")
    else:
        st.error("Ollama is not running")

    st.divider()
    st.subheader("Try an example")
    for example in EXAMPLES:
        if st.button(example, use_container_width=True):
            st.session_state["pending"] = example

    if st.button("Clear chat", use_container_width=True):
        st.session_state["history"] = []

# ---------------- main ----------------
st.title("🎓 Student Support Router")
st.caption(
    "Type a question. The AI picks the right department and the system checks its decision.")

if "history" not in st.session_state:
    st.session_state["history"] = []

for entry in st.session_state["history"]:
    with st.chat_message("user"):
        st.write(entry["query"])
    with st.chat_message("assistant"):
        show_result(entry["item"])

query = st.chat_input(
    "Ask your question...") or st.session_state.pop("pending", None)

if query:
    with st.chat_message("user"):
        st.write(query)

    with st.chat_message("assistant"):
        with st.spinner("Classifying..."):
            item = handle_query(query)
        show_result(item)

    st.session_state["history"].append({"query": query, "item": item})
