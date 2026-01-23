import yaml
import os

def load_config(filename="config.yaml"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, filename)

    with open(config_path, "r") as file:
        return yaml.safe_load(file)
