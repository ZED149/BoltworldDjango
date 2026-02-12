

# Imports
import requests
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from time import sleep
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
import re

class CheckOrders:
    """This class is reposnible for checking if there are new orders or not.
    """
    breaking_keywords = [
        "Debit / Credit Card Payments",
        "PayPal"
    ]

    def __init__(self):
        pass

    @staticmethod
    def check_new_orders():
        s = Service('C:\\Users\\salma\\OneDrive\\Desktop\\BoltworldDjango\\boltworld_automation\\chromedriver.exe')
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        driver.get('https://boltworld.co.uk/wp-login.php')
        # sleep(5000)
        username = 'bwf'
        password = 'GoldenBolt81$'
        usernamebox = driver.find_element(by=By.ID, value='user_login')
        sleep(2)
        usernamebox.send_keys(username)
        sleep(3)
        passwordbox = driver.find_element(by=By.ID, value='user_pass')
        passwordbox.send_keys(password)
        sleep(2)
        login = driver.find_element(by=By.ID, value='wp-submit')
        login.click()
        sleep(10)
        driver.get('https://boltworld.co.uk/wp-admin/edit.php?post_type=shop_order')
        sleep(10)
        table_data = driver.find_element(by=By.ID, value='the-list')
        with open('test.txt', 'w+') as file:
            file.write(table_data.text)
        html = driver.page_source
        with open('source', 'w', encoding='utf-8') as file:
            file.write(str(driver.page_source))
        orders = CheckOrders.extract_orders_without_printed('source')
        check = driver.find_element(by=By.ID, value=f'cb-select-{orders[0]['post_id']}')
        check.click()
        sleep(1)
        check = driver.find_element(by=By.ID, value=f'cb-select-{orders[1]['post_id']}')
        check.click()
        sleep(1)
        check = driver.find_element(by=By.ID, value=f'cb-select-{orders[2]['post_id']}')
        check.click()
        sleep(1)
        check = driver.find_element(by=By.ID, value=f'cb-select-{orders[3]['post_id']}')
        check.click()
        sleep(1)
        select_element = driver.find_element(By.NAME, 'action')
        select = Select(select_element)
        pdf_invoice = driver.find_element(By.CSS_SELECTOR, 'option[value=invoice]')
        pdf_invoice.click()
        sleep(2)
        driver.find_element(by=By.ID, value='doaction').click()
        sleep(5)
        
        # Store original window
        original_window = driver.current_window_handle

        # Wait for new tab to open
        WebDriverWait(driver, 10).until(EC.number_of_windows_to_be(2))

        # Switch to PDF tab
        for window_handle in driver.window_handles:
            if window_handle != original_window:
                driver.switch_to.window(window_handle)
                break

        sleep(3)

        # IMPROVED PRINTING APPROACH
        # Method 1: Try JavaScript window.print() with PyAutoGUI
        try:
            print("Attempting to print...")
            
            # Trigger browser's print dialog
            driver.execute_script('window.print();')
            
            # Give the print dialog time to fully load
            sleep(4)
            
            import pyautogui
            
            # Ensure the print dialog is in focus
            # Press Tab once to ensure we're on the Print button (in case focus is elsewhere)
            # pyautogui.press('tab')
            # sleep(0.5)
            
            # Press Enter to print
            pyautogui.press('enter')
            print("Print command sent")
            sleep(3)
            
        except Exception as e:
            print(f"Print error: {e}")
            
            # FALLBACK METHOD: Try Ctrl+P approach
            try:
                print("Trying fallback method with Ctrl+P...")
                from selenium.webdriver.common.keys import Keys
                from selenium.webdriver.common.action_chains import ActionChains
                
                ActionChains(driver).key_down(Keys.CONTROL).send_keys('p').key_up(Keys.CONTROL).perform()
                sleep(4)
                
                import pyautogui
                pyautogui.press('enter')
                sleep(3)
                
            except Exception as e2:
                print(f"Fallback method also failed: {e2}")

        sleep(2)
        
        # Close tab and return
        driver.close()
        driver.switch_to.window(original_window)

# check orders from table
    @staticmethod
    def extract_orders_without_printed(html_file):
        """
        Parse HTML and extract orders that are 'Processing' and don't have '@ PRINTED' in notes.
        
        Args:
            html_file: Path to HTML file
            
        Returns:
            List of dictionaries with order_number, post_id, status, and notes
        """
        # Read the HTML file
        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find all order rows (tr elements with id starting with 'post-')
        order_rows = soup.find_all('tr', id=re.compile(r'^post-\d+'))
        
        orders_without_printed = []
        
        for row in order_rows:
            # Extract post ID from the row id attribute
            post_id = row.get('id').replace('post-', '')
            
            # Find the order status column
            status_td = row.find('td', class_='order_status column-order_status')
            order_status = 'Unknown'
            
            if status_td:
                # Extract status text from the span inside mark tag
                status_span = status_td.find('span')
                if status_span:
                    order_status = status_span.get_text().strip()
            
            # Only process if status is "Processing"
            if order_status.lower() == 'processing':
                # Find the order notes column
                notes_td = row.find('td', class_='order_notes column-order_notes')
                
                if notes_td:
                    # Get all the text content in the notes column
                    notes_text = notes_td.get_text().strip()
                    
                    # Check if '@ PRINTED' is NOT in the notes (case-insensitive)
                    if 'PRINTED' not in notes_text.upper():
                        # Extract order number from the order_number column
                        order_number_td = row.find('td', class_='order_number')
                        
                        if order_number_td:
                            # Find the order number in the strong tag (it's inside an anchor)
                            strong_tag = order_number_td.find('strong')
                            if strong_tag:
                                # Extract order number (format: #090117 name)
                                order_text = strong_tag.get_text().strip()
                                # Split to get just the order number (first part before space)
                                order_number = order_text.split()[0] if order_text else 'N/A'
                                
                                orders_without_printed.append({
                                    'order_number': order_number,
                                    'post_id': post_id,
                                    'status': order_status,
                                    'notes': notes_text if notes_text else 'No notes'
                                })
        
        return orders_without_printed
        
        
