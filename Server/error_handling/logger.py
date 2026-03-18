import json
import os

def log_error_local(file_path, error_entry):
    """
    Logs an error entry to a specified file. Simgle entries are added to the end, does not return a valid json object currently
    
    :param file_path: Path to the log file.
    :param error_entry: Dictionary containing error details.
    """

    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    if not os.path.exists(file_path):
        with open(file_path, "w") as log_file:
            json.dump([], log_file)

    with open(file_path, "a") as log_file:
        json.dump(error_entry, log_file)
        log_file.write("\n")
    
