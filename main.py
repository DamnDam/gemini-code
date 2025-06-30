import sys
from google import genai
from google.genai import types
from config import API_KEY, MODEL_NAME, SYSTEM_PROMPT, WORKING_DIR, THINKING_DEPTH
from functions import schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file
from functions import get_files_info, get_file_content, write_file, run_python_file

def call_function(function_call_part: types.FunctionCall, verbose=False) -> types.Content:
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    function_name = function_call_part.name
    function_args = function_call_part.args

    functions_match = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }
    if function_name not in functions_match:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=str(function_name),
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    function_result = functions_match[function_name](**function_args,
                                                     working_directory=WORKING_DIR)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

def generate_content(client: genai.Client, user_prompt: str, verbose: bool):
    if verbose:
        print(f"User prompt: {user_prompt}\n")

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python_file,
        ]
    )

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]

    for i in range(THINKING_DEPTH):
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=SYSTEM_PROMPT
            )
        )

        if response.candidates:
            for candidate in response.candidates:
                content = candidate.content
                if content:
                    if content.parts:
                        for part in content.parts:
                            if hasattr(part, "text") and part.text:
                                print(part.text)
                    messages.append(content)

        if verbose and response.usage_metadata:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}\n")

        if not response.function_calls:
            return

        function_responses = []
        for function_call_part in response.function_calls:
            function_call_result: types.Content = call_function(function_call_part, verbose)
            if (
                not function_call_result.parts
                or not function_call_result.parts[0].function_response
            ):
                raise RuntimeError("Error processing function call result.")
            if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}\n")
            function_responses.append(function_call_result.parts[0])

        messages.append(types.Content(role="tool", parts=function_responses))
    print("Error: Too many iterations without a valid response.")


def main(user_prompt: str = "", flags: str = ""):
    if not API_KEY:
        print("Please set the GEMINI_API_KEY environment variable.")
        sys.exit(1)
    if not user_prompt:
        print("Please provide a prompt as a command line argument.")
        sys.exit(1)

    verbose = "--verbose" in flags

    client = genai.Client(api_key=API_KEY)
    generate_content(client, user_prompt, verbose)


if __name__ == "__main__":
    main(*sys.argv[1:])
