import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try: 
        full_path = os.path.abspath(os.path.join(working_directory,file_path))
        if not full_path.startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(full_path):
            return f'Error: File "{file_path}" not found.'
        if not full_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        full_args = ["python",file_path] + args
        process_results = subprocess.run(full_args,capture_output=True,timeout=30,cwd=working_directory)
        stdout = process_results.stdout.decode()
        stderr = process_results.stderr.decode()
        if not stdout and not stderr:
            return "No output produced."
        formatted_output = f'STDOUT: {stdout}\nSTDERR: {stderr}'
        if process_results.returncode == 0:
            return formatted_output
        else:
            return formatted_output + f'\nProcess exited with code {process_results.returncode}'
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path specifying the python file to be run, relative to the working directory. If there is no file or if the file is not '.py', an error will be returned.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of arguments to be made with the specified python file, all arguments in the list are strings."
            ),
        },
        required=["file_path"],
    ),
)