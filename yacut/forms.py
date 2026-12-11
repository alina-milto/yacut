"""Web forms for shortening links and uploading files."""
from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import URL, DataRequired, Length, Optional, Regexp

from yacut.constants import (
    INVALID_SHORT, INVALID_URL, ORIGINAL_LINK_MAX_LENGTH, SHORT_MAX_LENGTH
)


class URLForm(FlaskForm):
    """Form for creating a short link."""

    original_link = URLField(
        'Long link',
        validators=[
            DataRequired(message='This field is required.'),
            URL(message=INVALID_URL),
            Length(max=ORIGINAL_LINK_MAX_LENGTH),
        ]
    )
    custom_id = StringField(
        'Your short link (optional)',
        validators=[
            Optional(),
            Length(max=SHORT_MAX_LENGTH),
            Regexp(r'^[A-Za-z0-9]+$', message=INVALID_SHORT),
        ]
    )
    submit = SubmitField('Shorten')


class UploadForm(FlaskForm):
    """Form for uploading files to Yandex Disk."""

    files = MultipleFileField(
        'Files',
        validators=[DataRequired()]
    )
    submit = SubmitField('Upload')
