"""docstring :)"""
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import WebDriverException
import time
import pytest
import re
import os
from urllib.parse import urlparse

MAX_WAIT = 5

@pytest.fixture
def browser(request):
    """Selenium Firefox webdriver instance"""
    #os.putenv("QT_QPA_PLATFORM", "offscreen")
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

class TestNewVisitor:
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
                time.sleep(0.5)


    def test_can_start_a_list_and_retrive_it_later(self, browser, live_server):
        # Edith has heard about a cool new online to-do app. She goes
        # to check out its homepage
        browser.get(live_server.url)

        # She notices the page title and header mention to-do lists
        assert 'To-Do' in browser.title
        header_text = browser.find_element_by_tag_name('h1').text
        assert 'To-Do' in header_text
        # She is invited to enter a to-do item straight away
        inputbox = browser.find_element_by_id('id_new_item')
        assert inputbox.get_attribute('placeholder') == 'Enter a to-do item'

        # She types "Buy peacock feathers" into a text box (Edith's hobby
        # is typing fly-fishing lures)
        inputbox.send_keys('Buy peacock feathers')

        #When she hits enter, the page updates, and now the page lists
        # "1: Buy peacock feathers" as an item in a to-do list
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy peacock feathers')

        # There is still a text box inviting her to add another item. She
        # enters "Use peacock feathers to make a fly" (Edith is very methodical)
        inputbox = browser.find_element_by_id('id_new_item')
        inputbox.send_keys('Use peacock feathers to make a fly')
        inputbox.send_keys(Keys.ENTER)

        # The page updates again, and now shows both items on her list
        self.wait_for_row_in_list_table(browser, '1: Buy peacock feathers')
        self.wait_for_row_in_list_table(browser, '2: Use peacock feathers to make a fly')


        # Edith wonders whether the site will remember her list. Then she sees
        # that the site has generated a unique URL for her -- there is some
        # explanatory text to that effect.
        #assert True == False, "Finish the test!"

        # She visits that URL - her to-do list is still there.

        # Satisfied, she goes back to sleep

    def test_multiple_users_can_start_lists_at_different_urls(self, browser, live_server):
        # Edith starts a new to-do list
        browser.get(live_server.url)

        inputbox = browser.find_element_by_id('id_new_item')
        inputbox.send_keys('Buy peacock feathers')
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy peacock feathers')

        #She notices that her list has a unique URL
        edith_list_url = urlparse(browser.current_url).path
        assert re.match(r'/lists/.+', edith_list_url)

        # Now a new user, Francis comes along with the site
        ## We use a new browser session to make sure that no information
        ## of Edith's is coming through from cockies etc

        browser.quit()
        browser = webdriver.Firefox()

        # Francis visits the home page. There is no sign of Edith's
        # list
        browser.get(live_server.url)
        page_text = browser.find_element_by_tag_name('body').text
        assert 'Buy peacock feathers' not in page_text
        assert 'make a fly' not in page_text

        # Francis starts a new list by entering a new item. He
        # is less interesting than Edith...
        inputbox = browser.find_element_by_id('id_new_item')
        inputbox.send_keys('Buy milk')
        inputbox.send_keys(Keys.ENTER)
        self.wait_for_row_in_list_table(browser, '1: Buy milk')

        # Francis gets his own unique URL
        francis_list_url = urlparse(browser.current_url).path
        assert re.match(r'/lists/.+', francis_list_url)
        assert francis_list_url != edith_list_url

        # Again, there is no trace of Edith list
        page_text = browser.find_element_by_tag_name('body').text
        assert 'Buy peacock feathers' not in page_text
        assert 'Buy milk' in page_text

        # Satisfied they both go back to sleep
        browser.quit()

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

