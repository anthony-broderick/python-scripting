import os
import json
import shutil
from subprocess import PIPE, run
import sys

SENSOR_DIR_PATTERN = "sensor"
SENSOR_CODE_EXTENSION = ".go"
SENSOR_COMPILE_COMMAND = ["go", "build"]

def find_all_sensor_paths(source):
    sensor_paths = []

    # root - /Users/.../scripting/data
    # dirs - [list of all directories in ~/data]
    # files - [list of all files in ~/data]
    for root, dirs, files in os.walk(source):
        for directory in dirs:
            # directory is only name of the directory, so we have to join the path
            if SENSOR_DIR_PATTERN in directory.lower():
                path = os.path.join(source, directory)
                sensor_paths.append(path)
        break # break to only check first level of files in source dir

    return sensor_paths



def get_name_from_paths(paths, to_strip):
    new_names = []
    for path in paths:
        _, dir_name = os.path.split(path) # gives very last aspect of path
        new_dir_name = dir_name.replace(to_strip, "")
        new_names.append(new_dir_name)

    return new_names



def create_dir(path):
    if not os.path.exists(path):
        os.mkdir(path)



def copy_and_overwrite(source, destination):
    # recursive copy
    if os.path.exists(destination):
        shutil.rmtree(destination)  # remove tree  (recursive delete)
    shutil.copytree(source, destination) # copy source to destination



def make_json_metadata_file(path, sensor_dirs):
    data = {
        "sensorNames": sensor_dirs,
        "numberOfSensors": len(sensor_dirs)
    }
    with open(path, "w") as f:
        # write data into file
        # dump s will dump it into a string
        json.dump(data, f)



def compile_sensor_code(path):
    code_file_name = None
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith(SENSOR_CODE_EXTENSION):
                code_file_name = file
                break # one time

        break

    if code_file_name is None:
        return

    command = SENSOR_COMPILE_COMMAND + [code_file_name]
    run_command(command, path)



def run_command(command, path):
    current_working_directory = os.getcwd()
    os.chdir(path)  # change to path directory

    # PIPE - makes bridge b/w python code and process that we are using to run command
    result = run(command, stdout=PIPE, stdin=PIPE, universal_newlines=True)
    print("compile result", result)

    os.chdir(current_working_directory) # change back to current working directory



def main(source, target):
    current_working_dir = os.getcwd()   # where we are running this file from
    source_path = os.path.join(current_working_dir, source)
    target_path = os.path.join(current_working_dir, target)

    sensor_paths = find_all_sensor_paths(source_path)
    new_sensor_dirs = get_name_from_paths(sensor_paths, "_sensor")

    create_dir(target_path)

    # copy operation
    # zip takes matching elements in both arrays and combines them into a tuple
    # [1, 2, 3] and ["a", "b", "c"] --> (1, "a"), (2, "b"), (3, "c")
    for src, destination in zip(sensor_paths, new_sensor_dirs):
        destination_path = os.path.join(target_path, destination)
        copy_and_overwrite(src, destination_path)
        compile_sensor_code(destination_path)

    json_path = os.path.join(target_path, "metadata.json")
    make_json_metadata_file(json_path, new_sensor_dirs)



if __name__ == "__main__":
    args = sys.argv
    if len(args) != 3:
        raise Exception("You must pass a source and target directory only.")
    
    source, target = args[1:]
    main(source, target)