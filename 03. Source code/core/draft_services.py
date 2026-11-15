"""Draft persistence; callers own authorization and endpoint validation."""
from .models import Draft
from .drafts import has_content


def delete_draft(user, key):
    Draft.objects.filter(user=user, form_key=key).delete()


def save_draft(user, key, payload):
    if has_content(key, payload):
        Draft.objects.update_or_create(user=user, form_key=key, defaults={'payload': payload})
    else:
        delete_draft(user, key)


def store_picker_draft(user, key, payload):
    """Picker has validated its cart; preserve even an empty picker payload."""
    Draft.objects.update_or_create(user=user, form_key=key, defaults={'payload': payload})
