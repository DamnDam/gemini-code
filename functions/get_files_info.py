import os
from google.genai import types
from .common_files import secure_get_full_path

def get_files_info(working_directory, directory=None):
    try:
        full_path = secure_get_full_path(working_directory, directory)
    except Exception as e:
        return f'Error: Cannot list "{directory}" as {str(e)}'

    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'

    def get_file_info(file_name):
        file_path = os.path.join(full_path, file_name)
        try:
            return f"- {file_name}: file_size={os.path.getsize(file_path)} bytes, is_dir={os.path.isdir(file_path)}"
        except Exception as e:
            return f"Error: {file_name}: {e}"

    return '\n'.join(map(get_file_info, os.listdir(full_path)))

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
