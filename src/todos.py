import os
import yaml

# Known modules and the params each one requires. Validated before execution so
# malformed playbooks fail clearly instead of part way through a run.
required_params = {
    "copy": ["src", "dest", "backup"],
    "template": ["src", "dest", "vars"],
    "service": ["name", "state"],
    "sysctl": ["attribute", "value", "permanent"],
    "apt": ["name", "state"],
    "command": ["command"],
}


def check_format(file_name, data):
    if not isinstance(data, list) or not data:
        print("Error - Bad file syntax : " + file_name + " must be a non-empty list of tasks.")
        return False

    for module in data:
        if not isinstance(module, dict) or "module" not in module:
            print("Error - Bad file syntax : " + file_name + " use <module> as the main key on the yaml.")
            return False

        name = module["module"]
        if name not in required_params:
            print("Error - Bad file syntax : " + file_name + " unknown module <" + str(name) + ">. "
                  "Known modules: " + ", ".join(sorted(required_params)) + ".")
            return False

        params = module.get("params", {})
        if not isinstance(params, dict):
            print("Error - Bad file syntax : " + file_name + " <params> of module <" + name + "> must be a mapping.")
            return False

        for required in required_params[name]:
            if required not in params:
                print("Error - Bad file syntax : " + file_name + " module <" + name + "> is missing param <" +
                      required + ">.")
                return False

    return True


def todos(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            data = yaml.load(f, Loader=yaml.FullLoader)
            if check_format(file_name, data):
                return data
            return None
    else:
        print("Error - File : " + file_name + " doesnt exit.")
        return None
