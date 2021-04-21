from django.urls import resolve
from django.http import HttpRequest
import pytest

from lists.views import home_page

class TestHomePage:

    def test_root_resolves_to_home_page_view(self):
        found = resolve('/')
        assert found.func == home_page

    def test_home_page_returns_correct_html(self):
        request = HttpRequest()
        response = home_page(request)
        html = response.content.decode('utf8')
        assert html.startswith('<html>')
        assert '<title>To-Do lists</title>' in html
        assert html.endswith('</html>')
