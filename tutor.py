import tiktoken
from openai import OpenAI

from prompts import BASE_PROMPT, MODE_PROMPTS

MODEL = "gpt-4o-mini"
INPUT_PRICE = 0.15 / 1_000_000
OUTPUT_PRICE = 0.60 / 1_000_000

encoder = tiktoken.encoding_for_model(MODEL)

def pick_mode(text, last_mode):
    text = text.lower()
    if "\n" in text and (last_mode == "exercise" or last_mode == "explain"):
        return "feedback"
    elif "\n" in text:
        return "debug"
    elif "answer" in text or "check my" in text or "check this" in text:
        return "feedback"
    elif "error" in text or "my code" in text or "fix" in text or "def " in text or "crash" in text:
        return "debug"
    elif "exercise" in text or "problem" in text or "practice" in text or "quiz" in text:
        return "exercise"
    elif "example" in text or "show" in text or "demonstrate" in text:
        return "example"
    else:
        return "explain"

def show_tokens(text):
    tokens = encoder.encode(text)
    print("Number of tokens:", len(tokens))
    print("Token IDs:", tokens)
    for token in tokens:
        print("  ", token, "->", repr(encoder.decode([token])))

def get_input():
    text = input("\nYou: ")
    if text != "paste":
        return text
    print("Paste your code. Type END on a new line when done.")
    lines = []
    line = input()
    while line != "END":
        lines.append(line)
        line = input()
    return "\n".join(lines)+ "\n"

def main():
    # made here so importing this file doesn't need an api key
    client = OpenAI()

    history = []
    total_cost = 0
    total_input_tokens = 0
    total_output_tokens = 0
    mode = "start"

    print("AI Python Tutor")
    print("Type help to see the list of all valid commands.")

    while True:
        user_text = get_input()

        if user_text == "quit":
            print("Goodbye!")
            break

        if user_text == "help":
            print("paste            enter several lines of code, then type END")
            print("tokens <text>    see how text is split into tokens")
            print("cost             see the total cost so far")
            print("clear            forget the conversation and start fresh")
            print("help             show this list for command help")
            print("quit             exit the tutor")
            continue

        if user_text == "clear":
            history = []
            mode = "start"
            print("Conversation cleared. Starting fresh!")
            continue

        if user_text == "cost":
            print(f"Total input tokens: {total_input_tokens}")
            print(f"Total output tokens: {total_output_tokens}")
            print(f"Total cost so far: ${total_cost:.6f}")
            continue

        if user_text.startswith("tokens "):
            show_tokens(user_text[7:])
            continue

        mode = pick_mode(user_text, mode)
        system_message = BASE_PROMPT + "\n\n" + MODE_PROMPTS[mode]

        messages = [{"role": "system", "content": system_message}]
        messages = messages + history
        messages.append({"role": "user", "content": user_text})

        try:
            response = client.chat.completions.create(model=MODEL, messages=messages)
        except Exception as error:
            print("Sorry, something went wrong talking to the AI", error)
            continue
        reply = response.choices[0].message.content

        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        cost = input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE
        total_cost = total_cost + cost
        total_input_tokens = total_input_tokens + input_tokens
        total_output_tokens = total_output_tokens + output_tokens

        print(f"\n[Mode: {mode}]")
        print("Tutor:", reply)
        print(f"[Tokens in: {input_tokens}, out: {output_tokens}, cost: ${cost:.6f}]")

        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})
        history = history[-10:]


if __name__ == "__main__":
    main()
