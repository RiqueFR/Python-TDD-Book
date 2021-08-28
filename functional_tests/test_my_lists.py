from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY, SESSION_KEY, get_user_model
from django.contrib.sessions.backends.db import SessionStore
from .base import FunctionalTest, browser, live_server
User = get_user_model()

import pytest

class TestMyLists(FunctionalTest):

    def create_pre_authenticated_session(self, browser, live_server, email):
        user = User.objects.create(email=email)
        session = SessionStore()
        session[SESSION_KEY] = user.pk
        session[BACKEND_SESSION_KEY] = settings.AUTHENTICATION_BACKENDS[0]
        session.save()
        ## to set a cookie we need to first visit the domain.
        ## 404 pages load the quickest!
        browser.get(live_server.url + "/404_no_such_url/")
        browser.add_cookie(dict(
            name=settings.SESSION_COOKIE_NAME,
            value=session.session_key,
            path='/',
        ))

    def test_logged_in_users_lists_are_saved_as_my_lists(self, browser, live_server):
        email = 'edith@example.com'
        browser.get(live_server.url)
        self.wait_to_be_logged_out(browser, email=email)

        # Edith is logged-in user
        self.create_pre_authenticated_session(browser, live_server, email)
        browser.get(live_server.url)
        self.wait_to_be_logged_in(browser, email)
