import os
from google.genai import types
from .common_files import secure_get_full_path

def write_file(working_directory, file_path, content):
    try:
        full_path = secure_get_full_path(working_directory, file_path)
    except Exception as e:
        return f'Error: Cannot write to "{file_path}" as {str(e)}'

    file_dir = os.path.dirname(full_path)
    if not os.path.exists(file_dir):
        try:
            os.makedirs(file_dir)
        except Exception as e:
            return f'Error: Could not create directory "{file_dir}": {e}'
    try:
        with open(full_path, 'w') as file:
            file.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: Could not write to file "{file_path}": {e}'

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrite text content to the given file path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file.",
            ),
        },
    ),
)
