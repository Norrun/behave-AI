from functions.decorators import exceptions_to_string
import os
import subprocess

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
    