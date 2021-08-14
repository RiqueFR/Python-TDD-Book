"""docstring :)"""
from .base import FunctionalTest, browser, live_server
#from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import pytest

class TestLayoutAndStyling(FunctionalTest):
    def test_layout_and_styling(self, browser, live_server):
        # Edith goes to the home page
        #browser = webdriver.Firefox()
        print(live_server.url)
        print(type(browser))
        #browser.get(live_server.url)
        browser.get(live_server.url)
        #print(browser.page_source)
        browser.set_window_size(1024, 768)

        # She notices the input box is nicely centered
        inputbox = browser.find_element_by_id('id_new_item')
        assert abs(inputbox.location['x'] + inputbox.size['width'] / 2 - 512) < 10

        # She starts a new list and sees the input is nicely
        # centered there too
        inputbox.send_keys('testing')
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: testing')
        inputbox = browser.find_element_by_id('id_new_item')
        assert abs(inputbox.location['x'] + inputbox.size['width'] / 2 - 512) < 10
