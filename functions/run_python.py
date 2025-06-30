import os
import subprocess
from google.genai import types
from .common_files import secure_get_full_path

EXECUTION_TIMEOUT = 30  # seconds

def run_python_file(working_directory, file_path, args=[]):
    try:
        full_path = secure_get_full_path(working_directory, file_path)
    except Exception as e:
        return f'Error: Cannot execute "{file_path}" as {str(e)}'

    if not os.path.isfile(full_path):
        return f'Error: File "{file_path}" not found.'
    if not full_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        result = subprocess.run(
            ['python3', full_path, *args],
            capture_output=True,
            cwd=working_directory,
            timeout=EXECUTION_TIMEOUT
        )
        output = []
        if result.stdout:
            output.append(f"STDOUT: {result.stdout.decode()}")
        if result.stderr:
            output.append(f"STDERR: {result.stderr.decode()}")
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}.")
        if not output:
            output.append("No output produced.")
        return '\n'.join(output)
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run the given Python file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The Python file path to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Arguments to pass to the Python file.",
                ),
                description="Arguments to pass to the Python file.",
            ),
        },
    ),
)
