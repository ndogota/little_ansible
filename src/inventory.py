import os
import yaml

ssh_argument = ["ssh_address", "ssh_port", "ssh_user", "ssh_password", "ssh_key_file"]


def check_format(file_name, data):
    # Validate the inventory schema before anything is executed, so malformed
    # input fails clearly instead of crashing mid-run.
    if not isinstance(data, dict) or "hosts" not in data:
        print("Error - Bad file syntax : " + file_name + " use <hosts> as the main key on the yaml.")
        return False

    if not isinstance(data["hosts"], dict) or not data["hosts"]:
        print("Error - Bad file syntax : " + file_name + " <hosts> must contain at least one host.")
        return False

    for host in data["hosts"]:
        host_config = data["hosts"][host]

        if not isinstance(host_config, dict):
            print("Error - Bad file syntax : " + file_name + " host <" + str(host) + "> must be a mapping.")
            return False

        if "ssh_address" not in host_config:
            print("Error - Bad file syntax : " + file_name + " host <" + str(host) + "> is missing <ssh_address>.")
            return False

        for argument in host_config:
            if argument not in ssh_argument:
                print("Error - Bad file syntax : " + file_name + " use <ssh_address>, <ssh_port>, <ssh_user>, "
                                                                 "<ssh_password> or <ssh_key_file> as arguments.")
                return False

    return True


def inventory(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            data = yaml.load(f, Loader=yaml.FullLoader)
            if check_format(file_name, data):
                return data
            return None
    else:
        print("Error - File : " + file_name + " doesnt exit.")
        return None
