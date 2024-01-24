import logging
from flask import has_request_context, request
from logging.handlers import RotatingFileHandler


logger = logging.getLogger('SocialMediaAppLogger')
logger.setLevel(logging.DEBUG)


class NewFormatter(logging.Formatter):
    def format(self, record):
        record.name = 'Social media app'
        if has_request_context():
            record.url = request.url
        else:
            record.url = None
        record.levelname = record.levelname
        return super().format(record)


logFormatter = NewFormatter("%(asctime)s - %(url)s - %(levelname)s - %(name)s >>> %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")

consoleHandler = logging.StreamHandler()
consoleHandler.setFormatter(logFormatter)
logger.addHandler(consoleHandler)

fileHandler = RotatingFileHandler("logs.log", backupCount=100, maxBytes=1000000)
fileHandler.setFormatter(logFormatter)
logger.addHandler(fileHandler)
