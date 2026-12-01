import time

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

def test_login1():
    driver = webdriver.Edge()
    driver.get("http://localhost:8080/user/login")
    #定位元素
    a = driver.find_element(By.NAME, "username").send_keys("QWERT")
    b = driver.find_element(By.NAME, "password").send_keys("123")
    c = driver.find_element(By.NAME, "code").send_keys("123")
    d = driver.find_element(By.CLASS_NAME, "btn").click()

    assert True
    time.sleep(10)  # 停留10秒，看完页面再关闭
    driver.quit()

