import logging

import pytest
from django.conf import settings
from django.contrib.auth.models import User
from django.test import Client

from .models import Category, Task

DEFAULT_TASK_TITLE = "Buy milk"
DEFAULT_CATEGORY_NAME = "Favorite"

logger = logging.getLogger(__name__)


def pytest_configure():
    settings.STORAGES["staticfiles"]["BACKEND"] = (
        "django.contrib.staticfiles.storage.StaticFilesStorage"
    )


@pytest.fixture
def user_init(caplog):
    user = User.objects.create_user(username="testuser", password="testpass123")
    caplog.set_level(logging.INFO)
    logger.info("Default user created!")
    return user


@pytest.fixture
def client_factory(django_user_model):
    def _create(username):
        _user = django_user_model.objects.create_user(username=username, password=None)
        client = Client()
        client.force_login(user=_user)
        client.user = _user
        return client

    return _create


@pytest.fixture
def authenticated_client(client_factory):
    username = "testuser"
    client = client_factory(username=username)
    return client


@pytest.fixture
def multiple_authenticated_clients(client_factory):
    client = client_factory(username="testuser1")
    client1 = client_factory(username="testuser2")
    return (client, client1)


@pytest.fixture
def create_tasks(authenticated_client):
    def _create(amount):
        for i in range(amount):
            Task.objects.create(
                title=f"Task title {i}",
                description=f"Description for task #{i}",
                status="new",
                owner=authenticated_client.user,
            )

    return _create


@pytest.fixture
def category_init(user_init):
    category = Category.objects.create(name=DEFAULT_CATEGORY_NAME, owner=user_init)
    return category
