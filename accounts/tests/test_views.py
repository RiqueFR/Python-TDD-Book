from django.test import TestCase
from unittest.mock import patch, call
import accounts.views
from accounts.models import Token

import pytest

@patch('accounts.views.auth')
@pytest.mark.django_db
class TestLoginView(TestCase):
    def test_redirects_to_home_page(self, mock_auth):
        response = self.client.get('/accounts/login?token=abcd123')
        self.assertRedirects(response, '/')

    def test_calls_authenticate_with_uid_from_get_request(self, mock_auth):
        response = self.client.get('/accounts/login?token=abcd123')
        assert mock_auth.authenticate.call_args == call(
            response.wsgi_request, uid='abcd123'
        )

    def test_calls_auth_login_with_user_if_there_is_one(self, mock_auth):
        response = self.client.get('/accounts/login?token=abcd123')
        assert mock_auth.login.call_args == call(
            response.wsgi_request,
            mock_auth.authenticate.return_value
        )

    def test_does_not_login_if_user_is_not_authenticated(self, mock_auth):
        mock_auth.authenticate.return_value = None
        self.client.get('/accounts/login?token=abcd123')
        assert mock_auth.login.called == False

@pytest.mark.django_db
class TestSendLoginEmailView(TestCase):

    @patch('accounts.views.send_mail')
    def test_sends_mail_to_address_from_post(self, mock_send_mail):
        self.client.post('/accounts/send_login_email', data={
            'email': 'edith@example.com'
        })

        assert mock_send_mail.called == True
        (subject, body, from_email, to_list), kwargs = mock_send_mail.call_args
        assert subject == 'Your login link for Superlists'
        assert from_email == 'noreply@superlists'
        assert to_list ==  ['edith@example.com']

    @patch('accounts.views.messages')
    def test_adds_sucess_message(self, mock_messages):
        response = self.client.post('/accounts/send_login_email', data={
            'email': 'edith@example.com'
        })

        expected = "Check your email, we've sent you a link you can use to log in."
        assert mock_messages.success.call_args == call(response.wsgi_request, expected)

    def test_creates_token_associated_with_email(self):
        self.client.post('/accounts/send_login_email', data={
            'email': 'edith@example.com'
        })
        token = Token.objects.first()
        assert token.email == 'edith@example.com'

    @patch('accounts.views.send_mail')
    def test_sends_link_to_login_using_token_uid(self, mock_send_mail):
        self.client.post('/accounts/send_login_email', data={
            'email': 'edith@example.com'
        })
        token = Token.objects.first()
        expected_url = f'http://testserver/accounts/login?token={token.uid}'
        (subject, body, from_email, to_list), kwargs = mock_send_mail.call_args
        assert expected_url in body
    
