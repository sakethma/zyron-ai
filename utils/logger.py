# ZYRON/utils/logger.py
import logging

def setup_logger(name: str = "ZYRON") -> logging.Logger:
    """
    Sets up custom logging format for terminal stdout messages.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if not logger.handlers:
        handler = logging.StreamHandler()
        # Cyan-themed text labels for CLI debugging
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] (%(filename)s:%(lineno)d) :: %(message)s",
            datefmt="%H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
