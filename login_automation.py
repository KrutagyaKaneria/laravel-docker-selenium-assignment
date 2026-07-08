import random
import string
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def random_email():
    name = ''.join(random.choices(string.ascii_lowercase, k=8))
    return f"{name}@example.com"


def random_password(length=10):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


def main():
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    try:
        driver.get("http://da.adlynk.in:8080/login")
        time.sleep(2)

        email_field = driver.find_element(By.ID, "email")
        password_field = driver.find_element(By.ID, "password")

        test_email = random_email()
        test_password = random_password()

        email_field.send_keys(test_email)
        password_field.send_keys(test_password)

        print(f"Filled email: {test_email}")
        print(f"Filled password: {test_password}")

        time.sleep(3)

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
