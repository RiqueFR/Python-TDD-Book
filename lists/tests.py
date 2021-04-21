from django.urls import resolve
import pytest

from lists.views import home_page

class TestHomePage:

    def test_root_resolves_to_home_page_view(self):
        found = resolve('/')
        assert found.func == home_page
