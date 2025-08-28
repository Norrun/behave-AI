
from functions.decorators import exceptions_to_string, composer
import os
from config import *
import subprocess
from google.genai import types

# Get file content 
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

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of a specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to get content from, relative to the working directory.",
            ),
        },
    ),
)

# Get file info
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
        lambda e: [e, os.path.join(path,e)],
        lambda e, p: f"- {e}: file_size={os.path.getsize(p)} bytes, is_dir={os.path.isdir(p)}"
        ), content)
    text = "\n".join(texts)
    return text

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

# Run python file
@exceptions_to_string(formatter=lambda e: f"Error: executing Python file: {e}")
def run_python_file(working_directory, file_path, args=[]):
    abs_working = os.path.abspath(working_directory)
    path = os.path.abspath(os.path.join(abs_working, file_path))
    if not path.startswith(abs_working):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(path):
        return f'Error: File "{file_path}" not found.'
    if not (os.path.isfile(path) and path.endswith(".py")):
        return f'Error: "{file_path}" is not a Python file.'
    
    process = subprocess.run(args=["uv","run",path] + args,timeout=30,capture_output=True)
    out = process.stdout
    err = process.stderr

    if out == "" and err == "":
        return  "No output produced."
    details = [
        f"STDOUT:{out}",
        f"STDERR:{err}"
    ]
    if process.returncode != 0:
        details.append(f"Process exited with code {process.returncode}")
    text = "\n".join(details)
    return text

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="runs a specified python file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to the python file to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The arguments that gets passed to the python script",
                items= types.Schema(
                    format="arg",
                    title="arg",
                    type=types.Type.STRING,
                    description="An argument to be passed to the script"
                )
            ),
        },
    ),
)

# Write file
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

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Wrutes the content to a specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that gets written to the specified file.",
            ),
        },
    ),
)

# adding available functions
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

# calling the functions

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    result = ""
    work_dir = "./calculator"
    function_name = function_call_part.name
    function_args = function_call_part.args
    match function_name:
        case "get_file_content":
            result = get_file_content(work_dir, **function_args)
        case "get_files_info":
            result = get_files_info(work_dir,**function_args)
        case "run_python_file":
            result = run_python_file(work_dir,**function_args)
        case "write_file":
            result = write_file(work_dir,**function_args)


        case _:
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_name,
                        response={"error": f"Unknown function: {function_name}"},
                    )
                ],
            )

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result},
            )
        ],
    )