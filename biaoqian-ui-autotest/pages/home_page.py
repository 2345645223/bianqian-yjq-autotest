# -*- coding: utf-8 -*-
"""首页（templates/index.html）"""
from selenium.webdriver.common.by import By

from common.base_page import BasePage
from config.config import BASE_URL


class HomePage(BasePage):
    URL = BASE_URL + "/"
    EXPECTED_TITLE = "信息管理系统"

    LOGIN_LINK = (By.XPATH, "//a[@href='/user/login']")
    REGISTER_LINK = (By.XPATH, "//a[@href='/user/register']")

    def load(self):
        self.open(self.URL)
        return self

    def click_login(self):
        self.click(self.LOGIN_LINK)

    def click_register(self):
        self.click(self.REGISTER_LINK)
