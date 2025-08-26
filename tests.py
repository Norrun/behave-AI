import functions.get_files_info
from functions.get_file_content import *

#print(functions.get_files_info.get_files_info("calculator","."))
#print(functions.get_files_info.get_files_info("calculator", "pkg"))
#print(functions.get_files_info.get_files_info("calculator", "/bin"))
#print(functions.get_files_info.get_files_info("calculator", "../"))
#print(get_file_content("calculator","lorem.txt"))
print(get_file_content("calculator", "main.py"))
print(get_file_content("calculator", "pkg/calculator.py"))
print(get_file_content("calculator", "/bin/cat"))
print(get_file_content("calculator", "pkg/does_not_exist.py"))