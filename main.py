from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os


app = FastAPI()


# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# Load .env file
load_dotenv()


DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}


def convert_value(key, value):

    if key in ["port", "workers"]:
        return int(value)

    if key == "debug":
        return str(value).lower() in [
            "true",
            "1",
            "yes",
            "on"
        ]

    return str(value)



def get_config():

    config = DEFAULTS.copy()


    # Layer 2: YAML
    try:
        with open("config.development.yaml") as file:
            yaml_config = yaml.safe_load(file)

            if yaml_config:
                config.update(yaml_config)

    except FileNotFoundError:
        pass


    # Layer 3: .env
    env_file_values = {
        "NUM_WORKERS": "workers",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key"
    }


    for env_key, config_key in env_file_values.items():

        if env_key in os.environ:
            config[config_key] = os.environ[env_key]


    # Layer 4: OS environment APP_ variables

    app_env_mapping = {
        "APP_WORKERS": "workers",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key"
    }


    for env_key, config_key in app_env_mapping.items():

        if env_key in os.environ:
            config[config_key] = os.environ[env_key]


    return config



@app.get("/effective-config")
def effective_config(
    set: list[str] = Query(default=[])
):

    config = get_config()


    # Layer 5: CLI overrides
    for item in set:

        if "=" in item:
            key, value = item.split("=", 1)
            config[key] = value


    # Apply type conversion

    for key in config:

        config[key] = convert_value(
            key,
            config[key]
        )


    # Mask secret

    config["api_key"] = "****"


    return config