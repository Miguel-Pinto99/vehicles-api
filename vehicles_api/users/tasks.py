from celery import shared_task

from .models import User


@shared_task()
def get_users_count():
    """Count the users. A sample task that shows Celery is set up."""
    return User.objects.count()
