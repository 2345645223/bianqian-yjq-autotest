import time

import pytest
from selenium import webdriver   # 只导入顶层的webdriver
from pages import loginpage


class TestLogin():
    def test_login(self):
        self.driver = webdriver.Edge()
        a = loginpage.LoginPage(self.driver)
        a.loginpage("admin","admin123","123")
        time.sleep(10)  # 停留10秒，看完页面再关闭
        self.driver.quit()