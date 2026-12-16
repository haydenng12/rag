import logging.config
from pathlib import Path

import yaml


def configure():
    logging.config.dictConfig(yaml.safe_load(Path("config/logging_config.yaml").read_text()))
