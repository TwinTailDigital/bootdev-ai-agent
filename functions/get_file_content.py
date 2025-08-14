import os
from config import MAX_CHARS_READ
from google.genai import types

def get_file_content(working_directory, file_path):
    try: 
        full_path = os.path.abspath(os.path.join(working_directory,file_path))
        if not full_path.startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        with open(full_path,"r") as doc:
            file_content = doc.read(MAX_CHARS_READ)
            if len(file_content) == MAX_CHARS_READ:
                return f'{file_content}[...File "{file_path}" truncated at {MAX_CHARS_READ} characters]'
            else:
                return file_content
    except Exception as e:
        return f"Error: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieves the content of the specified file, within the constraints of the working directory. The respobse is character limited to a predefined MAX_CHARS_READ amount.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the file to be read, relative to the working directory. If there is no file, an error will be returned.",
            ),
        },
    ),
)