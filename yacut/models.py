"""Database model for short links."""
import random

from flask import url_for
from sqlalchemy.exc import IntegrityError

from yacut import db
from yacut.constants import (
    GENERATED_SHORT_LENGTH, INVALID_SHORT, MAX_GENERATION_ATTEMPTS,
    ORIGINAL_LINK_MAX_LENGTH, RESERVED_SHORTS, SHORT_ALLOWED_SYMBOLS,
    SHORT_EXISTS, SHORT_GENERATION_FAILED, SHORT_MAX_LENGTH, SHORT_PATTERN,
    URL_TOO_LONG
)


class ShortLinkError(ValueError):
    """Raised when a short link cannot be created."""


class URLMap(db.Model):
    """A long (original) link and its short name."""

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(ORIGINAL_LINK_MAX_LENGTH), nullable=False)
    short = db.Column(db.String(SHORT_MAX_LENGTH), unique=True, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=db.func.now())

    def get_short_link(self):
        """Return the full short link, e.g. http://localhost/abc123."""
        return url_for('redirect_view', short_id=self.short, _external=True)

    @staticmethod
    def get(short):
        """Find a link by its short name or return None."""
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def get_unique_short():
        """Generate a random short name that is not taken yet."""
        for _ in range(MAX_GENERATION_ATTEMPTS):
            short = ''.join(
                random.choices(SHORT_ALLOWED_SYMBOLS, k=GENERATED_SHORT_LENGTH)
            )
            if not URLMap.get(short):
                return short
        raise ShortLinkError(SHORT_GENERATION_FAILED)

    @staticmethod
    def create(original, short=None, commit=True):
        """Validate the data and save a new short link.

        If ``short`` is empty, a random one is generated.
        Raises ShortLinkError if the data is invalid.
        """
        if len(original) > ORIGINAL_LINK_MAX_LENGTH:
            raise ShortLinkError(URL_TOO_LONG)
        if short:
            if (len(short) > SHORT_MAX_LENGTH
                    or not SHORT_PATTERN.fullmatch(short)):
                raise ShortLinkError(INVALID_SHORT)
            if short in RESERVED_SHORTS or URLMap.get(short):
                raise ShortLinkError(SHORT_EXISTS)
        else:
            short = URLMap.get_unique_short()
        url_map = URLMap(original=original, short=short)
        db.session.add(url_map)
        if commit:
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                raise ShortLinkError(SHORT_EXISTS)
        return url_map
