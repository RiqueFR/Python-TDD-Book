from django.urls import resolve
from django.http import HttpRequest
from django.test import TestCase
from django.template.loader import render_to_string
import pytest

from lists.views import home_page

class TestHomePage(TestCase):

    def test_root_resolves_to_home_page_view(self):
        found = resolve('/')
        assert found.func == home_page

    def test_home_page_returns_correct_html(self):
        response = self.client.get('/')
        self.assertTemplateUsed(response, 'home.html')

    def test_can_save_POST_request(self):
        response = self.client.post('/', 
            data={'item_text':'A new list item'})
        assert 'A new list item' in response.content.decode()
        self.assertTemplateUsed(response, 'home.html')
