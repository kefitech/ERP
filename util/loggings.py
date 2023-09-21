import logging
import logging.config
from logging.handlers import RotatingFileHandler
from logging.handlers import TimedRotatingFileHandler


logging.config.dictConfig({
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console': {
            'format': '%(asctime)s %(name)-12s %(lineno)d  %(module)s %(levelname)-8s %(message)s'
        },
        'file': {
            'format': '%(asctime)s %(name)-12s %(lineno)d  %(module)s %(levelname)-8s %(message)s '
        },
        
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'console'
        },
        'file': {
            # 'level': 'INFO',
            # 'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'mode':'a',
            'maxBytes': 5000000,  # 100MB
            # 'maxBytes': 7000,  # 100MB
            'backupCount':10,
            'formatter': 'file',
            'filename': 'log_files/info.log',
            'encoding':'utf-8',
            'delay': 0
        }
    },
    'loggers': {
        # '': {
        #     # 'level': 'ERROR',
        #     'level': 'DEBUG',
        #     'handlers': ['console','file']
        # },
    
        'django': {
            'propagate': True,
            'level': 'DEBUG',
            'handlers': ['file'],
         }
    }
})

# logger = logging.getLogger(__name__)

