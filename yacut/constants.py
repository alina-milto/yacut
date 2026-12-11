import re
import string

ORIGINAL_LINK_MAX_LENGTH = 2048
SHORT_MAX_LENGTH = 16
GENERATED_SHORT_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 10
SHORT_ALLOWED_SYMBOLS = string.ascii_letters + string.digits
SHORT_PATTERN = re.compile(r'[A-Za-z0-9]+')
RESERVED_SHORTS = ('files',)

NO_REQUEST_BODY = 'Отсутствует тело запроса'
URL_REQUIRED = '"url" является обязательным полем!'
INVALID_URL = 'Указан недопустимый URL'
URL_TOO_LONG = 'Ссылка слишком длинная'
INVALID_SHORT = 'Указано недопустимое имя для короткой ссылки'
SHORT_EXISTS = 'Предложенный вариант короткой ссылки уже существует.'
SHORT_GENERATION_FAILED = 'Не удалось сгенерировать уникальную короткую ссылку'
SHORT_NOT_FOUND = 'Указанный id не найден'
DISK_UPLOAD_FAILED = 'Не удалось загрузить файлы на Яндекс Диск'
