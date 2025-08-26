from functions.decorators import exceptions_to_string
import os

@exceptions_to_string()
def write_file(working_directory, file_path, content):
    abs_working = os.path.abspath(working_directory)
    path = os.path.abspath(os.path.join(abs_working, file_path))
    if not path.startswith(abs_working):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    dir_path = os.path.dirname(path)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)
    with open(path, "w") as f:
        f.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
