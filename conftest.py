import pytest


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """Start without food pages. Migrations add a few, and tests count the pages they create."""
    from core.models import Product

    with django_db_blocker.unblock():
        Product.objects.all().delete()
