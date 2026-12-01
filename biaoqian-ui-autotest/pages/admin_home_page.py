# -*- coding: utf-8 -*-
"""管理后台首页（templates/admin/index.html）

页面内容：欢迎语 + 4 个统计卡片（信息总数 / 分类总数 / 标签总数 / 用户总数）。
所有管理页面都继承 AdminBasePage，共享顶部栏与左侧菜单。
"""
from selenium.webdriver.common.by import By

from config.config import ADMIN_BACKEND_TITLE, BASE_URL
from pages.admin_base_page import AdminBasePage


class AdminHomePage(AdminBasePage):
    URL = BASE_URL + "/admin/index"
    EXPECTED_TITLE = ADMIN_BACKEND_TITLE

    WELCOME_HEADING = (By.CSS_SELECTOR, ".welcome h2")
    WELCOME_TIP = (By.CSS_SELECTOR, ".welcome p")
    STAT_CARDS = (By.CSS_SELECTOR, ".stat-card")
    STAT_LABELS = (By.CSS_SELECTOR, ".stat-card h3")
    STAT_NUMBERS = (By.CSS_SELECTOR, ".stat-card .number")

    def load(self):
        self.open(self.URL)
        self.find_element(self.WELCOME_HEADING)
        return self

    def welcome_text(self) -> str:
        return self.get_text(self.WELCOME_HEADING)

    def welcome_tip(self) -> str:
        return self.get_text(self.WELCOME_TIP)

    def stat_items(self) -> dict:
        """返回 {统计项名称: 数值}，例如 {'信息总数': 5, ...}，保持页面顺序。"""
        labels = self.get_texts(self.STAT_LABELS)
        numbers = self.get_texts(self.STAT_NUMBERS)
        assert len(labels) == len(numbers), "统计卡片标题与数值数量不一致"
        return {label: int(number) for label, number in zip(labels, numbers)}
