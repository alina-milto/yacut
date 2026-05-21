import random
import string
import asyncio

from flask import flash, redirect, render_template, request

from yacut import app, db
from yacut.forms import URLForm, UploadForm
from yacut.models import URLMap
from yacut.utils import upload_files_to_disk

SYMBOLS = string.ascii_letters + string.digits
SHORT_LINK_LENGTH = 6


def get_unique_short_id():
    short_id = ''.join(
        random.choice(SYMBOLS) for _ in range(SHORT_LINK_LENGTH)
    )
    while URLMap.query.filter_by(short=short_id).first():
        short_id = ''.join(
            random.choice(SYMBOLS) for _ in range(SHORT_LINK_LENGTH)
        )
    return short_id


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if form.validate_on_submit():
        short_id = form.custom_id.data
        if not short_id:
            short_id = get_unique_short_id()
        if short_id == 'files':
            flash('Предложенный вариант короткой ссылки уже существует.')
            return render_template('index.html', form=form)
        if URLMap.query.filter_by(short=short_id).first():
            flash('Предложенный вариант короткой ссылки уже существует.')
            return render_template('index.html', form=form)
        url_map = URLMap(
            original=form.original_link.data,
            short=short_id
        )
        db.session.add(url_map)
        db.session.commit()
        return render_template('index.html', form=form, short_id=short_id)
    return render_template('index.html', form=form)


@app.route('/<string:short_id>')
def redirect_view(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(url_map.original)


@app.route('/files', methods=['GET', 'POST'])
def files_view():
    form = UploadForm()
    results = []
    if form.validate_on_submit():
        files = request.files.getlist('files')
        files_data = [(f.filename, f.read()) for f in files]
        disk_token = app.config.get('DISK_TOKEN', '')
        file_results = asyncio.run(
            upload_files_to_disk(files_data, disk_token)
        )
        for file_name, download_link in file_results:
            short_id = get_unique_short_id()
            url_map = URLMap(original=download_link, short=short_id)
            db.session.add(url_map)
            db.session.commit()
            results.append({
                'name': file_name,
                'short_link': request.host_url + short_id
            })
    return render_template('files.html', form=form, results=results)