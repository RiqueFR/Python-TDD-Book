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
        browser.find_element_by_id('id_new_item').send_keys(Keys.ENTER)

        # The page refreshes, and there is an error message saying
        # that list items cannot be blank
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('.has-error').text == "You can't an empty list item"
        )

        # She tries again with some text for the item, which now works
        browser.find_element_by_id('id_new_item').send_keys('Buy milk')
        browser.find_element_by_id('id_new_item').send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')

        # Perversely, she now decides to submit a second blank list item
        browser.find_element_by_id('id_new_item').send_keys(Keys.ENTER)

        #She receives a similar warning on the list page
        self.wait_for(
            browser,
            lambda: browser.find_element_by_css_selector('.has-error').text == "You can't an empty list item"
        )

        # And she can correct it by filling some text in
        browser.find_element_by_id('id_new_item').send_keys('Make tea')
        browser.find_element_by_id('id_new_item').send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')
        self.wait_for_row_in_list_table(browser, '2: Make tea')
        assert False, "Finish this test!"
