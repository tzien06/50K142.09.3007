"""Role-safe draft reads; never mutate a draft while reading."""
from .models import Draft
from .drafts import allowed_fields


def read_draft(user, key):
    draft = Draft.objects.filter(user=user, form_key=key).first()
    allowed = allowed_fields(key, user.role_id)
    return {field: value for field, value in (draft.payload if draft else {}).items()
            if field in allowed}
