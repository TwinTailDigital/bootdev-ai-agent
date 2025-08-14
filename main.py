import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import WORKING_DIR,MAX_LOOPS
from call_function import available_functions
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    
    system_prompt = '''
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

    - List files and directories
    - Get the content of those files
    - Run python files
    - Write files

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    
    '''

    print("Hello from bootdev-ai-agent!")
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    if len(sys.argv) >= 2:
        user_prompt = sys.argv[1]
    else:
        print('Usage: python main.py "prompt" --verbose(optional)')
        sys.exit(1)

    messages = [types.Content(role="user",parts=[types.Part(text=user_prompt)])]
    loop_count = 0
    while loop_count <= MAX_LOOPS:
        loop_count += 1

        if loop_count > MAX_LOOPS:
            print(f"Maximum iterations ({MAX_LOOPS}) reached.")
            break

        try:
            response = client.models.generate_content(model="gemini-2.0-flash-001",contents=messages,
                                                    config=types.GenerateContentConfig(tools=[available_functions],
                                                                                        system_instruction=system_prompt))
        except Exception as e:
            raise Exception(e)

        for candidate in response.candidates:
            messages.append(candidate.content)


        function_responses = []
        if response.function_calls:
            for called_function in response.function_calls:
                try:
                    func_output = function_call(called_function,verbose)
                    actual_response = func_output.parts[0].function_response.response
                    if verbose:
                        print(f"->{actual_response}")
                    function_responses.append(func_output.parts[0])
                except Exception as e:
                    raise Exception(e)
            messages.append(types.Content(role="user",parts=function_responses))
        elif response.text:
            print("Final response:")
            if verbose:
                print(f"User prompt: {user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
                print(response.text)
            else:
                print(response.text)
            break
        else:
            print("No function calls or text response received.")
            break


def function_call(called_function, verbose=False):
    funcs = {
        "get_file_content":get_file_content,
        "get_files_info":get_files_info,
        "run_python_file":run_python_file,
        "write_file":write_file,
        }
    arguments = {"working_directory":WORKING_DIR,**called_function.args}
    if verbose:
        print(f"Calling function: {called_function.name}({called_function.args})")
    else:
        print(f" - Calling function: {called_function.name}")
    if called_function.name in funcs:
        func_result = funcs[called_function.name](**arguments)
        return types.Content(
            role="tool",
            parts=[types.Part.from_function_response(
                name=called_function.name,
                response={"result": func_result}
            )
            ]
        )
    else:
        return types.Content(
            role="tool",
            parts=[types.Part.from_function_response(
                name=called_function.name,
                response={"error":f"Unknown function: {called_function.name}"},)]
        )

if __name__ == "__main__":
    main()
