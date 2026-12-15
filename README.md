# AI-Agent

A command-line coding agent written in Python. You give it a task in plain English, and it explores a project, reads and writes files, and runs Python code, calling the LLM in a loop until it has a final answer.

It works against a sandboxed sample project (a small calculator app in `calculator/`) and talks to models through [OpenRouter](https://openrouter.ai) using the OpenAI Python SDK.

Built while working through the [boot.dev](https://www.boot.dev) Backend Developer Path.

## How it works

```
prompt -> LLM -> tool call requested? --yes--> run the function -> append result to history --+
                        |                                                                       |
                        no                                                                      |
                        v                                                                       |
                  print final answer  <------------------ (repeat, up to 20 iterations) --------+
```

1. The user prompt and a system prompt start the conversation.
2. The model either answers or asks to call one of the available functions.
3. `call_function` parses the request, looks the function up in a name-to-function map, runs it, and returns a `tool` message.
4. The model's message and every tool result are appended to the conversation history, so the model sees everything that has happened so far.
5. The loop ends when the model responds without tool calls. A cap of 20 iterations prevents runaway loops, and hitting it exits with a non-zero code.

## Tools the agent can use

| Function | What it does |
|---|---|
| `get_files_info` | Lists files and directories, with sizes |
| `get_file_content` | Reads a file (output truncated at a configurable character limit) |
| `write_file` | Creates or overwrites a file |
| `run_python_file` | Runs a Python file with optional arguments and a timeout, and returns stdout and stderr |

Each function has a JSON schema declaration so the model knows its name, purpose, and required arguments.

## Project structure

```
.
├── main.py                  # CLI entry point and the agent loop
├── call_function.py         # Tool schemas list, name-to-function map, dispatcher
├── prompts.py               # System prompt
├── config.py                # Constants (e.g. file read limit)
├── functions/               # The four tool implementations and their schemas
├── calculator/              # Sandbox project the agent works inside
└── test_*.py                # Manual test scripts for each tool function
```

## Setup

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone <this-repo-url>
cd AI-Agent
uv sync
```

Create a `.env` file in the project root with your OpenRouter key:

```
OPENROUTER_API_KEY=your-key-here
```

`.env` is listed in `.gitignore` and should never be committed.

## Usage

```bash
uv run main.py "what files are in the root?"
uv run main.py "how does the calculator render results to the console?" --verbose
```

With `--verbose`, the agent prints the user prompt, each function call with its arguments, and each tool result:

```
User prompt: how does the calculator render results to the console?
 - Calling function: get_files_info({})
-> - main.py: file_size=749 bytes, is_dir=False
...
 - Calling function: get_file_content({'file_path': 'pkg/render.py'})
...
```

## Safety design and limitations

- **Path sandboxing.** The model never chooses the working directory. The code injects `./calculator` into every call, and each function resolves the requested path and rejects anything that escapes that directory (e.g. `../`).
- **Errors as data.** Tool functions return error strings instead of raising, so a bad request goes back to the model and it can correct itself. An unknown function name returns an error message the same way.
- **Not a full sandbox.** The sandboxing is path-based only. `run_python_file` executes arbitrary Python as the current user, so this project is for learning and should not be pointed at untrusted prompts or sensitive directories.
- **Free-tier models.** The default model is OpenRouter's free router, which can be rate limited (HTTP 429) and does not always choose the most direct tool call.

## Possible next steps

- Retry with backoff on rate-limit errors
- Run generated code in a container instead of a subprocess
- Add automated tests (the current tests are manual scripts)
