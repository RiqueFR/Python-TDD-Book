"""docstring :)"""
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import time
import pytest

@pytest.fixture(scope="module")
def browser():
    """Selenium Firefox webdriver instance"""
    browser = webdriver.Firefox()
    yield browser
    browser.quit()

class TestNewVisitor:
    def test_can_start_a_list_and_retrive_it_later(self, browser):
        # Edith has heard about a cool new online to-do app. She goes
        # to check out its homepage
        browser.get('http://localhost:8000')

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
        time.sleep(0.5)
        inputbox.send_keys(Keys.ENTER)
        time.sleep(2)

        table = browser.find_element_by_id('id_list_table')
        rows = table.find_elements_by_tag_name('tr')
        #assert any(row.text == '1: Buy peacock feathers' for row in rows), f'New to-do item did not appear in table. Contents were:\n{table.text}'
        assert '1: Buy peacock feathers' in [row.text for row in rows]

        # There is still a text box inviting her to add another item. She
        # enters "Use peacock feathers to make a fly" (Edith is very methodical)
        inputbox = browser.find_element_by_id('id_new_item')
        inputbox.send_keys('Use peacock feathers to make a fly')
        inputbox.send_keys(Keys.ENTER)
        time.sleep(2)

        # The page updates again, and now shows both items on her list
        table = browser.find_element_by_id('id_list_table')
        rows = table.find_elements_by_tag_name('tr')
        assert '2: Use peacock feathers to make a fly' in [row.text for row in rows]

        # Edith wonders whether the site will remember her list. Then she sees
        # that the site has generated a unique URL for her -- there is some
        # explanatory text to that effect.
        assert True == False, "Finish the test!"

        # She visits that URL - her to-do list is still there.

        # Satisfied, she goes back to sleep
