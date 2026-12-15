import os, argparse, sys
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")

if api_key is None:
    raise RuntimeError("API KEY NOT FOUND")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)


parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": args.user_prompt},
]

def agent_loop(messages: list[dict], verbose: bool):
    for _ in range(20):

        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )

        if response.usage is None:
            raise RuntimeError("Failed to retrieve usage data; the API request may have failed")

        message = response.choices[0].message
        messages.append(message)
        if message.tool_calls:
             for tool_call in message.tool_calls:
                result_message = call_function(tool_call, verbose)
                messages.append(result_message)
                if not result_message["content"]:
                    raise RuntimeError(f"{result_message} is empty.")
                if verbose:
                    print(f"-> {result_message['content']}")

        else:
            print(message.content)
            return

    print("Maximum number of iterations is reached. Limit (20)")
    sys.exit(1)

if args.verbose:
    print(f"User prompt: {args.user_prompt}")

agent_loop(messages, args.verbose)
