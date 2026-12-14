# In settings.py, at the top with other imports
import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent

# 1. Define the location for log files
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True) # Create the logs directory if it doesn't exist

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,

    # 2. Define Filters
    # Filters are used to pass records that meet certain criteria.
    'filters': {
        # This filter only passes records if DEBUG is True
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
        # Custom filters to allow only records of a specific level
        'info_level_only': {
            '()': 'django.utils.log.CallbackFilter',
            'callback': lambda record: record.levelno == 20 # 20 is the level number for INFO
        },
        'warning_level_only': {
            '()': 'django.utils.log.CallbackFilter',
            'callback': lambda record: record.levelno == 30 # 30 is WARNING
        },
        'error_level_only': {
            '()': 'django.utils.log.CallbackFilter',
            'callback': lambda record: record.levelno == 40 # 40 is ERROR
        },
    },

    # 3. Define Formatters
    # Formatters decide how the log messages are structured.
    'formatters': {
        # JSON formatter for production-ready, machine-readable logs
        'json_formatter': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(module)s %(funcName)s %(lineno)d %(message)s',
        },
        # Standard verbose formatter for development console output
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },

    # 4. Define Handlers
    # Handlers determine what happens to a log message (e.g., write to console, file).
    'handlers': {
        # Console handler for printing logs to the terminal
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose', # Use simple format for console
        },
        # File handler for DEBUG level logs
        'debug_file': {
            'level': 'DEBUG',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'debug.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5,
            'formatter': 'json_formatter',
            'filters': ['require_debug_true'], # Only active when DEBUG=True
        },
        # File handler for INFO level logs
        'info_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'info.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5,
            'formatter': 'json_formatter',
            'filters': ['info_level_only'], # Use the custom filter here
        },
        # File handler for WARNING level logs
        'warning_file': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'warning.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5,
            'formatter': 'json_formatter',
            'filters': ['warning_level_only'], # Use the custom filter here
        },
        # File handler for ERROR and CRITICAL level logs
        'error_file': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'error.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5,
            'formatter': 'json_formatter',
            'filters': ['error_level_only'], # Use the custom filter here
        },
    },

    # 5. Define Loggers
    # Loggers are the entry point. Code uses loggers to send messages.
    'loggers': {
        # The 'django' logger handles messages from the Django framework itself.
        'django': {
            'handlers': ['console', 'info_file', 'warning_file', 'error_file'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO'),
            'propagate': False, # Prevent messages from being passed to the root logger
        },
        # The 'root' logger is a catch-all for any other logger.
        # It's good practice to configure it.
        'root': {
            'handlers': ['console', 'debug_file', 'info_file', 'warning_file', 'error_file'],
            'level': os.getenv('LOG_LEVEL', 'INFO'),
        },
    },
}