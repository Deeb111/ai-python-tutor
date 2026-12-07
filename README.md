# AI Python Tutor

A simple command-line AI tutor for beginner Python students, built with the OpenAI API (`gpt-4o-mini`).
It has a terminal version and a Streamlit web version.

## Features

| Module | What it does | Try typing |
|---|---|---|
| Concept Explainer | Explains Python ideas simply | `explain what a function does` |
| Code Example Generator | Writes examples with comments | `show an example of a for loop` |
| Error Debugger | Finds and explains bugs | `paste`, then your broken code |
| Exercise Creator | Makes short practice problems | `give me a problem about while loops` |
| Feedback Provider | Checks your answer and scores it | `paste` your answer after an exercise |

Other commands:
- `paste`: type or paste several lines of code, then type `END` on its own line when done
- `tokens <text>`: shows how text is split into tokens
- `cost`: shows the total tokens and cost so far
- `clear`: forgets the conversation and starts fresh
- `help`: shows all commands in a list
- `quit`: exits

The tutor remembers the last 10 messages (5 questions and 5 replies), and shows the tokens and cost of every reply.

## Example

A real session with the tutor (Error Debugger):

```
You: paste
Paste your code. Type END on a new line when done.
for i in range(5)
    print(i)
END

[Mode: debug]
Tutor: What Went Wrong:
The problem is with the line that starts your loop. It is missing a colon at the end. It should look like this: `for i in range(5):`

Fixed Code:
for i in range(5):
    print(i)

Tip:
Always remember to add a colon `:` at the end of your `for` loops and other control statements like `if`. This tells Python that the following indented lines belong to that block.
[Tokens in: 140, out: 102, cost: $0.000082]
```

## Files

- `tutor.py`: the chat loop, mode picking, tokens and cost
- `prompts.py`: the instructions sent to the AI for each mode
- `app.py`: the web version built with Streamlit

## Setup

```bash
pip install -r requirements.txt
```

Set your API key (Windows):

```
set OPENAI_API_KEY=your-key-here
```

PowerShell:

```
$env:OPENAI_API_KEY="your-key-here"
```


Mac:

```bash
export OPENAI_API_KEY="your-key-here"
```

Run it:

```bash
python tutor.py
```

Or run the web version:

```bash
python -m streamlit run app.py
```

It opens in your browser. Paste code straight into the chat box and use Shift+Enter for new lines. If you didn't set the key in your terminal you can paste it in the sidebar. The sidebar also shows the cost so far and a token viewer.

## Troubleshooting

| Problem | Fix |
|---|---|
| `No module named openai` | Run `pip install -r requirements.txt` |
| `api_key must be set` | Set your key with the `set` or `export` command, again in each new terminal |
| `You have no credits remaining` | Add credit at platform.openai.com under Billing |
| Wrong mode picked | Use clearer words like "explain", "example", "exercise" or "fix", or type `paste` for code |

## Pricing used

`gpt-4o-mini`: $0.15 per 1M input tokens, $0.60 per 1M output tokens.
