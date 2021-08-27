from django.core import mail
from selenium.webdriver.common.keys import Keys
import re

from .base import FunctionalTest, browser, live_server
import pytest

TEST_EMAIL = 'edith@example.com'
SUBJECT = 'Your login link for Superlists'

class TestLogin(FunctionalTest):

    def test_can_get_email_link_to_log_in(self, browser, live_server):
        # Edith goes to the awesome superlists site
        # and notices a "Log in" section in the navbar for the first time
        # It's telling her to enter her email address, so she does
        browser.get(live_server.url)
        browser.find_element_by_name('email').send_keys(TEST_EMAIL)
        browser.find_element_by_name('email').send_keys(Keys.ENTER)

        # A message appears telling her an email has been sent
        self.wait_for(browser, lambda:
            'Check your email' in browser.find_element_by_tag_name('body').text
        )

        # She checks her email and finds a message
        email = mail.outbox[0]
        assert TEST_EMAIL in email.to
        assert email.subject == SUBJECT

        # It has a url link in it
        assert 'Use this link to log in' in email.body
        url_search = re.search(r'http://.+/.+$', email.body)
        if not url_search:
            assert False, f'could not find url in email body:\n{email.body}'
        url = url_search.group(0)
        assert live_server.url in url

        # She click it
        browser.get(url)

        # She is logged in!
        self.wait_for(browser, lambda:
            browser.find_element_by_link_text('Log out')
        )
        navbar = browser.find_element_by_css_selector('.navbar')
        assert TEST_EMAIL in navbar.text

        # Now she logs out
        browser.find_element_by_link_text('Log out').click()

        # She is logged out
        self.wait_for(
            browser,
            lambda: browser.find_element_by_name('email')
        )
        navbar = browser.find_element_by_css_selector('.navbar')
        assert TEST_EMAIL not in navbar.text
