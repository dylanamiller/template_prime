"""
Production logging configuration for the application.
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path


def setup_logging():
    """Configure logging for production use."""
    
    # Get log level from environment
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    
    # Create logs directory if it doesn't exist
    log_dir = Path(os.getenv('LOG_FILE_PATH', '/app/logs')).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[]
    )
    
    # Get root logger
    logger = logging.getLogger()
    
    # Console handler for development
    if os.getenv('ENVIRONMENT', 'development') == 'development':
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    # File handler for all environments
    log_file_path = os.getenv('LOG_FILE_PATH', '/app/logs/app.log')
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        maxBytes=10_485_760,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Error file handler for errors and above
    error_file_path = os.getenv('ERROR_LOG_PATH', '/app/logs/app_errors.log')
    error_handler = logging.handlers.RotatingFileHandler(
        error_file_path,
        maxBytes=10_485_760,  # 10MB
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    logger.addHandler(error_handler)
    
    # Set specific logger levels
    logging.getLogger('sqlalchemy').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)

    logger.info("Logging configuration completed")


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger for a specific module."""
    return logging.getLogger(name)