"""docstring :)"""
from .base import FunctionalTest, browser, live_server

from selenium.webdriver.common.keys import Keys
import pytest
import time

class TestItemValidation(FunctionalTest):
    def _get_error_element(self, browser):
        return browser.find_element_by_css_selector('.has-error')

    def test_cannot_add_empty_list_items(self, browser, live_server):
        # Edith goes to the home page and accidentally tries to submit
        # an empty list item. She hits Enter on the empty input box
        browser.get(live_server.url)
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)

        # The browser intercepts the request, and does not load the
        # list page
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('#id_text:invalid')
        )

        # She starts typing some text for the new item and the error disappears
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Buy milk')
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('#id_text:valid')
        )

        # And she can submit it successfully
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')

        # Perversely, she now decides to submit a second blank list item
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)

        # Again, the browser will not comply
        self.wait_for_row_in_list_table(browser, '1: Buy milk')
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('#id_text:invalid')
        )

        # And she can correct it by filling some text in
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Make tea')
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('#id_text:valid')

        )

        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')
        self.wait_for_row_in_list_table(browser, '2: Make tea')

    def test_cannot_add_duplicate_items(self, browser, live_server):
        # Edith goes to the home page and starts a new list
        browser.get(live_server.url)
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Buy wellies')
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy wellies')

        # She accidentally tries to enter a duplicate item
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Buy wellies')
        inputbox.send_keys(Keys.ENTER)

        # She sees a helpful error message
        self.wait_for(browser, lambda:
            self._get_error_element(browser).text ==
            "You've already got this in your list"
        )

    def test_errors_message_are_cleared_on_input(self, browser, live_server):
        # Edith starts a list and causes a validation error:
        browser.get(live_server.url)
        self.get_item_input_box(browser).send_keys('Banter too thick')
        self.get_item_input_box(browser).send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Banter too thick')
        self.get_item_input_box(browser).send_keys('Banter too thick')
        self.get_item_input_box(browser).send_keys(Keys.ENTER)

        self.wait_for(browser, lambda:
            self._get_error_element(browser).is_displayed()
        )

        # She starts typing in the input box to clear the error
        self.get_item_input_box(browser).send_keys('a')

        # She is pleased to see that the error message desappears
        self.wait_for(browser, lambda:
            not self._get_error_element(browser).is_displayed()
        )
