# AI Python Tutor

A simple command-line AI tutor for beginner Python students, built with the OpenAI API (`gpt-4o-mini`).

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
- `cost`: shows the total cost so far
- `quit`: exits

The tutor remembers the last 10 messages (5 questions and 5 replies), and shows the tokens and cost of every reply.

## Files

- `tutor.py`: the chat loop, mode picking, tokens and cost
- `prompts.py`: the instructions sent to the AI for each mode

## Setup

```bash
pip install -r requirements.txt
```

Set your API key (Windows):

```
set OPENAI_API_KEY=your-key-here
```

Mac:

```bash
export OPENAI_API_KEY="your-key-here"
```

Run it:

```bash
python tutor.py
```

## Pricing used

`gpt-4o-mini`: $0.15 per 1M input tokens, $0.60 per 1M output tokens.