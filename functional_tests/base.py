"""docstring :)"""
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
import time
import pytest
import re
import os

MAX_WAIT = 5

@pytest.fixture
def browser(request):
    """Selenium Firefox webdriver instance"""
    browser = webdriver.Firefox()
    yield browser
    browser.quit()

@pytest.fixture
def live_server(request, live_server):
    staging_server = os.environ.get('STAGING_SERVER')
    if staging_server:
        class A:
            url = None
            _live_server_modified_settings = None
        aux = live_server._live_server_modified_settings
        live_server = A()
        live_server.url = "http://" + staging_server
        live_server._live_server_modified_settings = aux
    return live_server

class FunctionalTest:
    def wait_for_row_in_list_table(self, browser, row_text):
        start_time = time.time()
        while True:
            try:
                table = browser.find_element_by_id('id_list_table')
                rows = table.find_elements_by_tag_name('tr')
                assert row_text in [row.text for row in rows]
                return
            except (AssertionError, WebDriverException) as e:
                if time.time() - start_time > MAX_WAIT:
                    raise e
                time.sleep(0.3)

    def wait_for(self, browser, fn):
        start_time = time.time()
        while True:
            try:
                assert fn()
                return
            except (AssertionError, WebDriverException) as e:
                if time.time() - start_time > MAX_WAIT:
                    raise e
                time.sleep(0.3)

    def get_item_input_box(self, browser):
        return browser.find_element_by_id('id_text')

    def wait_to_be_logged_in(self, browser, email):
        self.wait_for(
            browser,
            lambda: browser.find_element_by_link_text('Log out')
        )
        navbar = browser.find_element_by_css_selector('.navbar')
        assert email in navbar.text

    def wait_to_be_logged_out(self, browser, email):
        self.wait_for(
            browser,
            lambda: browser.find_element_by_name('email')
        )
        navbar = browser.find_element_by_css_selector('.navbar')
        assert email not in navbar.text
