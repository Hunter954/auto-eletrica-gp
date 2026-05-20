from werkzeug.utils import secure_filename

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def safe_filename(filename):
    return secure_filename(filename or '')

def required_fields(form, fields):
    missing = [label for key, label in fields.items() if not (form.get(key) or '').strip()]
    return missing
