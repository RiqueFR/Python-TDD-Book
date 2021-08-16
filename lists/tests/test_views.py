import pytest
from django.test import TestCase
from django.utils.html import escape

from lists.views import home_page
from lists.models import Item, List
from lists.forms import ItemForm

@pytest.mark.django_db
class TestHomePage(TestCase):

    def test_uses_home_template(self):
        response = self.client.get('/')
        #response = client.get('/')
        self.assertTemplateUsed(response, 'home.html')

    def test_home_page_uses_item_form(self):
        response = self.client.get('/')
        assert isinstance(response.context['form'], ItemForm)

@pytest.mark.django_db
class TestListView(TestCase):
    def test_uses_list_template(self):
        list_ = List.objects.create()
        response = self.client.get(f'/lists/{list_.id}/')
        #response = client.get(f'/lists/{list_.id}/')
        self.assertTemplateUsed(response, 'list.html')

    def test_display_all_list_items(self):
        correct_list = List.objects.create()
        Item.objects.create(text='itemey 1', list=correct_list)
        Item.objects.create(text='itemey 2', list=correct_list)
        
        other_list = List.objects.create()
        Item.objects.create(text='other list item 1', list=other_list)
        Item.objects.create(text='other list item 2', list=other_list)

        response = self.client.get(f'/lists/{correct_list.id}/')

        assert 'itemey 1' in response.content.decode()
        assert 'itemey 2' in response.content.decode()
        assert 'other list item 1' not in response.content.decode()
        assert 'other list item 2' not in response.content.decode()

    def test_passes_correct_list_to_template(self):
        other_list = List.objects.create()
        correct_list = List.objects.create()

        response = self.client.get(f'/lists/{correct_list.id}/')

        assert response.context['list'] == correct_list

    def test_validation_errors_end_up_on_lists_page(self):
        list_ = List.objects.create()
        response = self.client.post(
            f'/lists/{list_.id}/',
            data={'item_text': ''}
        )
        assert response.status_code == 200
        self.assertTemplateUsed(response, 'list.html')
        expected_error = escape("You can't have an empty list item")
        assert expected_error in response.content.decode()

@pytest.mark.django_db
class TestNewList(TestCase):
    def test_can_save_POST_request(self):
        response = self.client.post('/lists/new',
            data={'item_text':'A new list item'})

        assert Item.objects.count() == 1
        new_item = Item.objects.first()
        assert new_item.text == 'A new list item'

    def test_redirects_after_POST(self):
        response = self.client.post('/lists/new',
            data={'item_text':'A new list item'})
        new_list = List.objects.first()
        self.assertRedirects(response, f'/lists/{new_list.id}/')
        #assert response.status_code == 302 #redirect
        #assert response['location'] == '/lists/the-only-list-in-the-world/'
    def test_validation_errors_are_sent_back_to_home_page_template(self):
        response = self.client.post('/lists/new', data={'item_text': ''})
        assert response.status_code == 200
        self.assertTemplateUsed(response, 'home.html')
        expected_error = escape("You can't have an empty list item")
        assert expected_error in response.content.decode()

    def test_invalid_list_items_arent_saved(self):
        self.client.post('/lists/new', data={'item_text': ''})
        assert List.objects.count() == 0
        assert Item.objects.count() == 0

    def test_can_save_POST_request_an_existing_list(self):
        other_list = List.objects.create()
        correct_list = List.objects.create()
        self.client.post(f'/lists/{correct_list.id}/',
            data={'item_text':'A new list item for an existing list'})

        assert Item.objects.count() == 1
        new_item = Item.objects.first()
        assert new_item.text == 'A new list item for an existing list'
        assert new_item.list == correct_list

    def test_POST_redirects_to_list_view(self):
        other_list = List.objects.create()
        correct_list = List.objects.create()

        response = self.client.post(f'/lists/{correct_list.id}/',
            data={'item_text':'A new list item for an existing list'})
        self.assertRedirects(response, f'/lists/{correct_list.id}/')
