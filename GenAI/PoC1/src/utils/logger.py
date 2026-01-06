import logging, logging.config, yaml, os

def setup_logging(config_path: str = "config/logging_config.yaml"):
    if os.path.exists(config_path):
        with open(config_path) as f:
            cfg = yaml.safe_load(f)
        logging.config.dictConfig(cfg)
    else:
        logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("app")
