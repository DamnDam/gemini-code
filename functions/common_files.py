import os

def secure_get_full_path(working_directory, file_path):
    """
    Check if the given path is within the specified working directory.
    """
    if not file_path:
        return os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not full_path.startswith(os.path.abspath(working_directory)):
        raise Exception("it is outside the permitted working directory")
    return full_path
