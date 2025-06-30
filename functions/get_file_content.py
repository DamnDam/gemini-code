
import os
from google.genai import types
from .common_files import secure_get_full_path
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
    try:
        full_path = secure_get_full_path(working_directory, file_path)
    except Exception as e:
        return f'Error: Cannot read "{file_path}" as {str(e)}'

    if not os.path.isfile(full_path):
        return f'Error: "{file_path}" is not a regular file'

    with open(full_path, "r") as f:
        file_content_string = f.read(MAX_CHARS)
    if len(file_content_string) == MAX_CHARS:
        file_content_string += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    return file_content_string

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the content of a given file, truncating it if appropriate, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read from, relative to the working directory.",
            ),
        },
    ),
)
