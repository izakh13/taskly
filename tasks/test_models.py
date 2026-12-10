import pytest
from django.db import IntegrityError, transaction

from tasks.models import Category, Task

from .conftest import DEFAULT_CATEGORY_NAME, DEFAULT_TASK_TITLE


@pytest.mark.django_db
def test_task_title(user_init):
    task = Task.objects.create(title=DEFAULT_TASK_TITLE, owner=user_init)
    assert task.title == DEFAULT_TASK_TITLE


@pytest.mark.django_db
def test_default_values(user_init):
    task = Task.objects.create(title=DEFAULT_TASK_TITLE, owner=user_init)
    expected_description = ""
    expected_done = "new"
    assert task.description == expected_description
    assert task.status == expected_done
    assert task.created_at is not None
    assert task.owner == user_init
    assert task.category is None


@pytest.mark.django_db
def test_str_represantation(user_init):
    task = Task.objects.create(title=DEFAULT_TASK_TITLE, owner=user_init)
    exp_str = f"{DEFAULT_TASK_TITLE} ({task.created_at.strftime('%d.%m.%Y %H:%M')})"
    assert str(task) == exp_str


@pytest.mark.django_db
def test_category_name(user_init):
    category = Category.objects.create(name=DEFAULT_CATEGORY_NAME, owner=user_init)
    assert category.name == DEFAULT_CATEGORY_NAME
    assert category.owner == user_init


@pytest.mark.django_db
def test_task_category(user_init, category_init):
    task = Task.objects.create(title=DEFAULT_TASK_TITLE, owner=user_init)
    task.category = category_init
    task.save()
    task.refresh_from_db()
    assert task.category == category_init


@pytest.mark.django_db
def test_delete_category(user_init, category_init):
    task = Task.objects.create(title=DEFAULT_TASK_TITLE, owner=user_init)
    task.category = category_init
    task.save()
    task.refresh_from_db()
    assert task.category == category_init
    category_init.delete()
    task.refresh_from_db()
    assert category_init.DoesNotExist
    assert task.category is None
    assert task.title == DEFAULT_TASK_TITLE


@transaction.atomic
@pytest.mark.django_db
def test_duplicate_category(user_init, category_init):
    try:
        with transaction.atomic():
            Category.objects.create(name=DEFAULT_CATEGORY_NAME, owner=user_init)
    except IntegrityError as e:
        assert e
    category_count = Category.objects.filter(name=DEFAULT_CATEGORY_NAME).count()
    assert category_count == 1
    assert category_init.name == DEFAULT_CATEGORY_NAME


@pytest.mark.django_db
def test_same_category_for_diff_users(multiple_authenticated_clients):
    first_user, second_user = multiple_authenticated_clients
    category_first_user = Category.objects.create(
        name=DEFAULT_CATEGORY_NAME, owner=first_user.user
    )
    category_second_user = Category.objects.create(
        name=DEFAULT_CATEGORY_NAME, owner=second_user.user
    )
    assert category_first_user.name == DEFAULT_CATEGORY_NAME
    assert category_first_user.owner == first_user.user
    assert category_second_user.name == DEFAULT_CATEGORY_NAME
    assert category_second_user.owner == second_user.user
