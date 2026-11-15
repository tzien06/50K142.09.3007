"""Transaction boundaries for SQLite operations that will write.

Acquire SQLite's writer slot before reading snapshots. DEFERRED transactions
can otherwise hold each other's read locks when both upgrade to writers.
"""
from contextlib import contextmanager
from django.db import connections, transaction


@contextmanager
def write_atomic(using='default'):
    connection = connections[using]
    if connection.vendor != 'sqlite' or connection.in_atomic_block:
        with transaction.atomic(using=using):
            yield
        return
    connection.ensure_connection()
    # Django 5.2's SQLite backend uses this connection-local mode for BEGIN.
    # Restore it even when BEGIN, business validation, or COMMIT fails.
    previous = connection.transaction_mode
    connection.transaction_mode = 'IMMEDIATE'
    try:
        with transaction.atomic(using=using):
            yield
    finally:
        connection.transaction_mode = previous
