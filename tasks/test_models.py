import pytest
from django.db import IntegrityError, transaction

from tasks.models import Category, Task


@pytest.mark.django_db
def test_task_title(user_init):
    task = Task.objects.create(title="Buy milk", owner=user_init)
    expected_title = "Buy milk"
    assert task.title == expected_title


@pytest.mark.django_db
def test_default_values(user_init):
    task = Task.objects.create(title="Buy milk", owner=user_init)
    expected_description = ""
    expected_done = "new"
    assert task.description == expected_description
    assert task.status == expected_done
    assert task.created_at is not None
    assert task.owner == user_init


@pytest.mark.django_db
def test_str_represantation(user_init):
    task = Task.objects.create(title="Buy milk", owner=user_init)
    expected_str = f"Buy milk ({task.created_at.strftime('%d.%m.%Y %H:%M')})"
    assert str(task) == expected_str


@pytest.mark.django_db
def test_category_name(user_init):
    category = Category.objects.create(name="Favorite", owner=user_init)
    expected_name = "Favorite"
    assert category.name == expected_name
    assert category.owner == user_init


@pytest.mark.django_db
def test_task_category(user_init):
    category = Category.objects.create(name="Favorite", owner=user_init)
    task = Task.objects.create(title="Buy milk", owner=user_init)
    task.category = category
    task.save()
    task.refresh_from_db()
    assert task.category == category


@pytest.mark.django_db
def test_delete_category(user_init):
    category = Category.objects.create(name="Favorite", owner=user_init)
    task = Task.objects.create(title="Buy milk", owner=user_init)
    task.category = category
    task.save()
    task.refresh_from_db()
    assert task.category == category
    category.delete()
    task.refresh_from_db()
    assert category.DoesNotExist
    assert task.category is None
    assert task.title == "Buy milk"


@transaction.atomic
@pytest.mark.django_db
def test_duplicate_category(user_init):
    category = Category.objects.create(name="Favorite", owner=user_init)
    try:
        with transaction.atomic():
            Category.objects.create(name="Favorite", owner=user_init)
    except IntegrityError as e:
        assert e
    category_count = Category.objects.filter(name="Favorite").count()
    assert category_count == 1
    assert category.name == "Favorite"


@pytest.mark.django_db
def test_same_category_for_diff_users(multiple_authenticated_clients):
    first_user, second_user = multiple_authenticated_clients
    category_first_user = Category.objects.create(
        name="Favorite", owner=first_user.user
    )
    category_second_user = Category.objects.create(
        name="Favorite", owner=second_user.user
    )
    assert category_first_user.name == "Favorite"
    assert category_first_user.owner == first_user.user
    assert category_second_user.name == "Favorite"
    assert category_second_user.owner == second_user.user
