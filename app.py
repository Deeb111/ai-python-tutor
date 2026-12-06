# streamlit web version of the tutor
# run it with: streamlit run app.py

import os

import streamlit as st
from openai import OpenAI, OpenAIError

from prompts import BASE_PROMPT, MODE_PROMPTS
from tutor import INPUT_PRICE, MODEL, OUTPUT_PRICE, encoder, pick_mode

# same memory size as the terminal version (5 questions and 5 replies)
REMEMBERED_MESSAGE_COUNT = 10


def set_up_tutor_state():
    defaults = {
        "chat_log": [],
        "remembered_messages": [],
        "last_mode": "start",
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "total_cost": 0.0,
    }
    for state_name, starting_value in defaults.items():
        if state_name not in st.session_state:
            st.session_state[state_name] = starting_value


def clear_conversation():
    st.session_state.chat_log = []
    st.session_state.remembered_messages = []
    st.session_state.last_mode = "start"


def show_student_message(student_text):
    # multi line messages are pasted code so show them as code
    if "\n" in student_text and "```" not in student_text:
        st.code(student_text, language="python")
    else:
        st.markdown(student_text)


def stream_tutor_reply(openai_client, tutor_messages, reply_usage):
    response_stream = openai_client.chat.completions.create(
        model=MODEL,
        messages=tutor_messages,
        stream=True,
        stream_options={"include_usage": True},
    )
    for response_chunk in response_stream:
        # the last chunk has the token counts and no text
        if response_chunk.usage:
            reply_usage["input_tokens"] = response_chunk.usage.prompt_tokens
            reply_usage["output_tokens"] = response_chunk.usage.completion_tokens
        if response_chunk.choices and response_chunk.choices[0].delta.content:
            yield response_chunk.choices[0].delta.content


def describe_usage(input_tokens, output_tokens):
    reply_cost = input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE
    return reply_cost, f"Tokens in: {input_tokens}, out: {output_tokens}, cost: ${reply_cost:.6f}"


def show_token_viewer():
    st.subheader("Token viewer")
    text_to_split = st.text_area("See how text gets split into tokens", height=80)
    if not text_to_split:
        return
    token_ids = encoder.encode(text_to_split)
    st.caption(f"Number of tokens: {len(token_ids)}")
    token_rows = [{"token id": token_id, "text": repr(encoder.decode([token_id]))} for token_id in token_ids]
    st.dataframe(token_rows, hide_index=True)


def render_sidebar():
    with st.sidebar:
        typed_api_key = st.text_input(
            "OpenAI API key",
            type="password",
            help="Only needed if OPENAI_API_KEY isn't set in your terminal",
        )
        if st.button("Clear chat"):
            clear_conversation()
            st.rerun()

        st.subheader("Cost so far")
        st.caption(f"Input tokens: {st.session_state.total_input_tokens}")
        st.caption(f"Output tokens: {st.session_state.total_output_tokens}")
        st.caption(f"Total cost: ${st.session_state.total_cost:.6f}")

        show_token_viewer()
    return typed_api_key


def make_openai_client(typed_api_key):
    api_key = typed_api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        return OpenAI(api_key=api_key)
    except OpenAIError:
        return None


def answer_student(openai_client, student_text):
    tutor_mode = pick_mode(student_text, st.session_state.last_mode)
    system_message = BASE_PROMPT + "\n\n" + MODE_PROMPTS[tutor_mode]
    tutor_messages = [{"role": "system", "content": system_message}]
    tutor_messages += st.session_state.remembered_messages
    tutor_messages.append({"role": "user", "content": student_text})

    st.session_state.chat_log.append({"role": "user", "content": student_text})
    with st.chat_message("user"):
        show_student_message(student_text)

    with st.chat_message("assistant"):
        st.caption(f"Mode: {tutor_mode}")
        reply_usage = {"input_tokens": 0, "output_tokens": 0}
        try:
            reply_text = st.write_stream(stream_tutor_reply(openai_client, tutor_messages, reply_usage))
        except OpenAIError as api_error:
            st.error(f"Sorry, something went wrong talking to the AI: {api_error}")
            return

    reply_cost, usage_text = describe_usage(reply_usage["input_tokens"], reply_usage["output_tokens"])
    st.session_state.total_input_tokens += reply_usage["input_tokens"]
    st.session_state.total_output_tokens += reply_usage["output_tokens"]
    st.session_state.total_cost += reply_cost
    st.session_state.last_mode = tutor_mode

    st.session_state.chat_log.append(
        {"role": "assistant", "content": reply_text, "mode": tutor_mode, "usage_text": usage_text}
    )
    st.session_state.remembered_messages += [
        {"role": "user", "content": student_text},
        {"role": "assistant", "content": reply_text},
    ]
    st.session_state.remembered_messages = st.session_state.remembered_messages[-REMEMBERED_MESSAGE_COUNT:]
    # rerun so the sidebar totals catch up
    st.rerun()


def show_chat_log():
    for chat_entry in st.session_state.chat_log:
        with st.chat_message(chat_entry["role"]):
            if chat_entry["role"] == "user":
                show_student_message(chat_entry["content"])
            else:
                st.caption(f"Mode: {chat_entry['mode']}")
                st.markdown(chat_entry["content"])
                st.caption(chat_entry["usage_text"])


def main():
    st.set_page_config(page_title="AI Python Tutor", page_icon="🐍")
    set_up_tutor_state()
    typed_api_key = render_sidebar()

    st.title("AI Python Tutor")
    st.caption(
        "Ask about a Python idea, ask for an example or a practice problem, or paste your code "
        "to get it fixed or checked. Use Shift+Enter for a new line."
    )

    openai_client = make_openai_client(typed_api_key)
    if openai_client is None:
        st.warning("Add your OpenAI API key in the sidebar, or set OPENAI_API_KEY before running the app.")
        st.stop()

    show_chat_log()
    student_text = st.chat_input("Ask a Python question or paste code")
    if student_text:
        answer_student(openai_client, student_text)


main()
