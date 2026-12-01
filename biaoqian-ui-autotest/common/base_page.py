# -*- coding: utf-8 -*-
"""页面对象基类（POM）：封装最常用的元素操作和显式等待。"""
import os
import time
from datetime import datetime

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from common.logger import get_logger
from config.config import DEFAULT_TIMEOUT, SCREENSHOT_DIR


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.logger = get_logger()
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    # ---------- 打开页面 ----------
    def open(self, url: str):
        self.logger.info("打开页面：%s", url)
        self.driver.get(url)

    # ---------- 元素定位（带显式等待） ----------
    def find_element(self, locator: tuple):
        """等待元素出现并返回。locator 写法：(By.NAME, 'username')"""
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_clickable(self, locator: tuple):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def find_elements(self, locator: tuple):
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def is_element_present(self, locator: tuple, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def find_elements_now(self, locator: tuple):
        """不等待，直接返回当前匹配到的元素列表（用于断言“没有数据”的场景）。"""
        return self.driver.find_elements(*locator)

    def is_element_visible(self, locator: tuple, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    # ---------- 常用操作 ----------
    def click(self, locator: tuple):
        self.logger.info("点击元素：%s", locator)
        self.find_clickable(locator).click()

    def input_text(self, locator: tuple, text: str):
        self.logger.info("输入文本：%s -> %s", locator, text)
        el = self.find_element(locator)
        el.clear()
        el.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        return self.find_element(locator).text

    def get_texts(self, locator: tuple) -> list:
        """返回一组元素的可视文本（已去首尾空白）。"""
        return [el.text.strip() for el in self.find_elements_now(locator)]

    def get_attribute(self, locator: tuple, name: str) -> str:
        return self.find_element(locator).get_attribute(name)

    def is_text_present(self, text: str) -> bool:
        return text in self.driver.page_source

    def get_title(self) -> str:
        return self.driver.title

    def get_current_url(self) -> str:
        return self.driver.current_url

    def refresh(self):
        self.driver.refresh()

    def execute_script(self, script: str, *args):
        return self.driver.execute_script(script, *args)

    # ---------- 下拉框 ----------
    def select_by_visible_text(self, locator: tuple, text: str):
        select = Select(self.find_element(locator))
        self.logger.info("下拉框选择：%s -> %s", locator, text)
        select.select_by_visible_text(text)

    def get_selected_option_text(self, locator: tuple) -> str:
        return Select(self.find_element(locator)).first_selected_option.text.strip()

    def get_option_texts(self, locator: tuple) -> list:
        return [opt.text.strip() for opt in Select(self.find_element(locator)).options]

    # ---------- 弹窗（alert）处理 ----------
    def wait_alert(self, timeout: int = 10):
        return WebDriverWait(self.driver, timeout).until(EC.alert_is_present())

    def get_alert_text_and_accept(self) -> str:
        alert = self.wait_alert()
        text = alert.text
        self.logger.info("弹窗提示：%s", text)
        alert.accept()
        return text

    def dismiss_alert(self) -> str:
        """取消弹窗（confirm 的“取消”分支），返回弹窗文本。"""
        alert = self.wait_alert()
        text = alert.text
        self.logger.info("取消弹窗：%s", text)
        alert.dismiss()
        return text

    def is_alert_present(self, timeout: float = 1) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
            return True
        except TimeoutException:
            return False

    # ---------- 等待 URL ----------
    def wait_url_contains(self, url_part: str, timeout: int = 10):
        return WebDriverWait(self.driver, timeout).until(
            EC.url_contains(url_part))

    def wait_value(self, locator: tuple, expected: str, timeout: int = None):
        """等待输入框的 value 变成期望值（用于表单查询后服务端回显）。"""
        return WebDriverWait(self.driver, timeout or DEFAULT_TIMEOUT).until(
            lambda d: d.find_element(*locator).get_attribute("value") == expected)

    # ---------- 截图 ----------
    def save_screenshot(self, name: str = None) -> str:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        name = name or f"shot_{datetime.now():%Y%m%d_%H%M%S}"
        path = os.path.join(SCREENSHOT_DIR, f"{name}.png")
        self.driver.save_screenshot(path)
        self.logger.info("截图保存：%s", path)
        return path

    # ---------- 简单固定等待（仅在验证码刷新等无法显式等待的场景使用） ----------
    @staticmethod
    def sleep(seconds: float):
        time.sleep(seconds)
