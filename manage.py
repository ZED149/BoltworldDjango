#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from boltworld_automation import CheckOrders


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BoltworldDjango.settings')
    # Ensure stdout and stderr are available
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(["manage.py", "runserver", "--noreload"])
    # execute_from_command_line(sys.argv)


if __name__ == '__main__':
    CheckOrders.check_new_orders()
    main()
