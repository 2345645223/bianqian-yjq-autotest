# -*- coding: utf-8 -*-
"""用户注册页（templates/user/register.html）"""
from selenium.webdriver.common.by import By

from common.base_page import BasePage
from common.captcha_helper import CaptchaHelper
from config.config import BASE_URL, CAPTCHA_MAX_RETRY


class RegisterPage(BasePage):
    URL = BASE_URL + "/user/register"

    USERNAME_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.NAME, "password")
    NICKNAME_INPUT = (By.NAME, "nickname")
    EMAIL_INPUT = (By.NAME, "email")
    PHONE_INPUT = (By.NAME, "phone")
    CODE_INPUT = (By.NAME, "code")
    CAPTCHA_IMG = (By.CSS_SELECTOR, ".captcha-box img")
    SUBMIT_BTN = (By.CSS_SELECTOR, "#registerForm button")
    LOGIN_LINK = (By.XPATH, "//a[@href='/user/login']")

    def load(self):
        self.open(self.URL)
        return self

    def fill_form(self, username, password, nickname, code,
                  email="", phone=""):
        self.input_text(self.USERNAME_INPUT, username)
        self.input_text(self.PASSWORD_INPUT, password)
        self.input_text(self.NICKNAME_INPUT, nickname)
        self.input_text(self.EMAIL_INPUT, email)
        self.input_text(self.PHONE_INPUT, phone)
        self.input_text(self.CODE_INPUT, code)

    def submit(self):
        self.click(self.SUBMIT_BTN)

    def register_with_captcha(self, username, password, nickname,
                              email="", phone="",
                              max_retry: int = CAPTCHA_MAX_RETRY) -> str:
        """带验证码识别的注册，识别错误自动刷新重试，返回 alert 文本。"""
        alert_text = ""
        for i in range(1, max_retry + 1):
            self.logger.info("第 %s 次尝试注册：%s", i, username)
            captcha_img = self.find_element(self.CAPTCHA_IMG)
            code = CaptchaHelper.recognize(captcha_img)
            self.fill_form(username, password, nickname, code, email, phone)
            self.submit()
            alert_text = self.get_alert_text_and_accept()
            if alert_text == "注册成功，请登录":
                return alert_text
            if "验证码" not in alert_text:
                return alert_text
            if i < max_retry:
                # 验证码错误：重新加载注册页换一张验证码
                self.load()
        return alert_text
