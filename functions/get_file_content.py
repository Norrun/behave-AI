# from genericpath import isfile
from functions.decorators import exceptions_to_string
import os
from config import *
@exceptions_to_string()
def get_file_content(working_directory, file_path):
    abs_working = os.path.abspath(working_directory)
    path = os.path.abspath(os.path.join(abs_working, file_path))
    if not path.startswith(abs_working):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    with open(path,"r") as f:
        return f.read(MAX_CHARS)