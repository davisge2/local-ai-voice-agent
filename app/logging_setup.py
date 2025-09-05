import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from .util_paths import logs_dir

def setup_production_logging():
    """Set up production logging with rotation"""
    log_file = logs_dir() / "agent.log"
    handler = RotatingFileHandler(
        log_file, 
        maxBytes=5_000_000,  # 5MB
        backupCount=5, 
        encoding="utf-8"
    )
    
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s :: %(message)s"
    )
    handler.setFormatter(formatter)
    
    # Console handler for immediate feedback
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    logging.basicConfig(
        level=logging.INFO, 
        handlers=[handler, console_handler],
        format="%(asctime)s %(levelname)s %(name)s :: %(message)s"
    )
    
    logger = logging.getLogger("agent")
    logger.info("Production logging initialized with rotation")
    return logger