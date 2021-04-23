from django.urls import resolve
from django.http import HttpRequest
from django.test import TestCase
from django.template.loader import render_to_string
import pytest

from lists.views import home_page
from lists.models import Item

class TestItemModel:
    def save_and_retrive_item(self):
        first_item = Item()
        first_item.text = 'The first (ever) list item'
        first_item.save()

        second_item = Item()
        second_item.text = 'Item the second'
        second_item.save()

        saved_items = Item.objects.all()
        assert saved_items.count() == 2

        first_saved_item = saved_items[0]
        second_saved_item = saved_items[1]
        assert first_saved_item.text == 'The first (ever) list item'
        assert second_saved_item.text == 'Item the second'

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
