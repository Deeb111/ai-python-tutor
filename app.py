# streamlit web version of the tutor
# run it with: streamlit run app.py

import streamlit as st
from openai import OpenAI, OpenAIError

from prompts import BASE_PROMPT, MODE_PROMPTS
from tutor import INPUT_PRICE, MODEL, OUTPUT_PRICE, pick_mode

# same memory size as the terminal version (5 questions and 5 replies)
REMEMBERED_MESSAGE_COUNT = 10


def set_up_tutor_state():
    defaults = {
        "chat_log": [],
        "remembered_messages": [],
        "last_mode": "start",
    }
    for state_name, starting_value in defaults.items():
        if state_name not in st.session_state:
            st.session_state[state_name] = starting_value


def show_student_message(student_text):
    # multi line messages are pasted code so show them as code
    if "\n" in student_text and "```" not in student_text:
        st.code(student_text, language="python")
    else:
        st.markdown(student_text)


def describe_usage(input_tokens, output_tokens):
    reply_cost = input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE
    return reply_cost, f"Tokens in: {input_tokens}, out: {output_tokens}, cost: ${reply_cost:.6f}"


def make_openai_client():
    try:
        return OpenAI()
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
        try:
            with st.spinner("Thinking..."):
                response = openai_client.chat.completions.create(model=MODEL, messages=tutor_messages)
        except OpenAIError as api_error:
            st.error(f"Sorry, something went wrong talking to the AI: {api_error}")
            return
        reply_text = response.choices[0].message.content
        _, usage_text = describe_usage(response.usage.prompt_tokens, response.usage.completion_tokens)
        st.markdown(reply_text)
        st.caption(usage_text)

    st.session_state.last_mode = tutor_mode
    st.session_state.chat_log.append(
        {"role": "assistant", "content": reply_text, "mode": tutor_mode, "usage_text": usage_text}
    )
    st.session_state.remembered_messages += [
        {"role": "user", "content": student_text},
        {"role": "assistant", "content": reply_text},
    ]
    st.session_state.remembered_messages = st.session_state.remembered_messages[-REMEMBERED_MESSAGE_COUNT:]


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

    st.title("AI Python Tutor")
    st.caption(
        "Ask about a Python idea, ask for an example or a practice problem, or paste your code "
        "to get it fixed or checked. Use Shift+Enter for a new line."
    )

    openai_client = make_openai_client()
    if openai_client is None:
        st.warning("Set OPENAI_API_KEY before running the app.")
        st.stop()

    show_chat_log()
    student_text = st.chat_input("Ask a Python question or paste code")
    if student_text:
        answer_student(openai_client, student_text)


main()
