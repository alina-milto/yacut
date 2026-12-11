"""Limits and user-facing messages shared by the app."""
import re
import string

ORIGINAL_LINK_MAX_LENGTH = 2048
SHORT_MAX_LENGTH = 16
GENERATED_SHORT_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 10
SHORT_ALLOWED_SYMBOLS = string.ascii_letters + string.digits
SHORT_PATTERN = re.compile(r'[A-Za-z0-9]+')
RESERVED_SHORTS = ('files',)

NO_REQUEST_BODY = 'Request body is missing.'
URL_REQUIRED = '"url" is a required field.'
INVALID_URL = 'Invalid URL.'
URL_TOO_LONG = 'The link is too long.'
INVALID_SHORT = 'Invalid short link name.'
SHORT_EXISTS = 'This short link already exists.'
SHORT_GENERATION_FAILED = 'Could not generate a unique short link.'
SHORT_NOT_FOUND = 'Short link not found.'
DISK_UPLOAD_FAILED = 'Could not upload files to Yandex Disk.'
