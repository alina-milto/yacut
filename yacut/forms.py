from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import URL, DataRequired, Length, Optional, Regexp

from yacut.constants import (
    INVALID_SHORT, INVALID_URL, ORIGINAL_LINK_MAX_LENGTH, SHORT_MAX_LENGTH
)


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле'),
            URL(message=INVALID_URL),
            Length(max=ORIGINAL_LINK_MAX_LENGTH),
        ]
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        validators=[
            Optional(),
            Length(max=SHORT_MAX_LENGTH),
            Regexp(r'^[A-Za-z0-9]+$', message=INVALID_SHORT),
        ]
    )
    submit = SubmitField('Создать')


class UploadForm(FlaskForm):
    files = MultipleFileField(
        'Файлы',
        validators=[DataRequired()]
    )
    submit = SubmitField('Загрузить')
