import os
from functions.decorators import exceptions_to_string, composer

@exceptions_to_string()
def get_files_info(working_directory, directory="."):
    abs_working = os.path.abspath(working_directory)
    path = os.path.abspath(os.path.join(abs_working, directory))
    if not path.startswith(abs_working):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    if not os.path.isdir(path):
        return f'Error: "{directory}" is not a directory'
    
    content = os.listdir(path)
    texts = map(composer(
        lambda e: (e,os.path.join(path,e)),
        lambda e, p: f"- {e}: file_size={os.path.getsize(p)} bytes, is_dir={os.path.isdir(p)}"
        ), content)
    text = "\n".join(texts)
    return text

from google.genai import types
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

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
    ]
)