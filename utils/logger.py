import logging

def init_logger() -> logging.Logger:
    """Initializes the logger.

    Returns:
         logging.Logger
             Instance of the configured logger.
    """
    logger = logging.getLogger('CGMAnalysisLogger')
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    return logger