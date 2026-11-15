"""Pure text normalization shared by read filters."""
import unicodedata


def search_key(value):
    return unicodedata.normalize('NFC', value).casefold().replace('–', '-').replace('—', '-')

