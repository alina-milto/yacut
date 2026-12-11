"""Website pages: link shortener, redirects and file uploads."""
import asyncio

from flask import flash, redirect, render_template

from yacut import app, db
from yacut.constants import DISK_UPLOAD_FAILED
from yacut.forms import UploadForm, URLForm
from yacut.models import ShortLinkError, URLMap
from yacut.utils import DiskUploadError, upload_files_to_disk


@app.route('/', methods=['GET', 'POST'])
def index_view():
    """Main page with the link shortening form."""
    form = URLForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)
    try:
        url_map = URLMap.create(form.original_link.data, form.custom_id.data)
    except ShortLinkError as error:
        flash(str(error))
        return render_template('index.html', form=form)
    return render_template(
        'index.html', form=form, short_link=url_map.get_short_link()
    )


@app.route('/<string:short_id>')
def redirect_view(short_id):
    """Redirect from a short link to the original one."""
    url_map = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(url_map.original)


@app.route('/files', methods=['GET', 'POST'])
def files_view():
    """Upload files to Yandex Disk and create short links to them."""
    form = UploadForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)
    files_data = [(file.filename, file.read()) for file in form.files.data]
    try:
        download_links = asyncio.run(
            upload_files_to_disk(files_data, app.config['DISK_TOKEN'])
        )
    except DiskUploadError:
        flash(DISK_UPLOAD_FAILED)
        return render_template('files.html', form=form)
    results = []
    for (file_name, _), link in zip(files_data, download_links):
        url_map = URLMap.create(link, commit=False)
        results.append(
            {'name': file_name, 'short_link': url_map.get_short_link()}
        )
    db.session.commit()
    return render_template('files.html', form=form, results=results)
