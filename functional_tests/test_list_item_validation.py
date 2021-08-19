"""docstring :)"""
from .base import FunctionalTest, browser, live_server
#from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import pytest

class TestItemValidation(FunctionalTest):
    def test_cannot_add_empty_list_items(self, browser, live_server):
        # Edith goes to the home page and accidentally tries to submit
        # an empty list item. She hits Enter on the empty input box
        browser.get(live_server.url)
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)

        # The page refreshes, and there is an error message saying
        # that list items cannot be blank
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('.has-error').text == "You can't have an empty list item"
        )

        # She tries again with some text for the item, which now works
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Buy milk')

        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')

        # Perversely, she now decides to submit a second blank list item
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)

        #She receives a similar warning on the list page
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('.has-error').text == "You can't have an empty list item"
        )

        # And she can correct it by filling some text in
        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys('Make tea')

        inputbox = self.get_item_input_box(browser)
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')
        self.wait_for_row_in_list_table(browser, '2: Make tea')
