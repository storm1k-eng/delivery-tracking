import logging
from pathlib import Path



def get_logger(log_path):
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)


    logger = logging.getLogger("delivery_app")
    logger.setLevel(logging.INFO)
    logger.propagate = False


    if not any(getattr(handler, "baseFilename", None) == str(path.resolve())
               for handler in logger.handlers):
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
        logger.addHandler(handler)
    return logger