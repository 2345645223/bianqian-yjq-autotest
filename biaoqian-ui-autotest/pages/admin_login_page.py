# -*- coding: utf-8 -*-
"""管理员登录页（templates/admin/login.html）

表单字段：name=username / password / code
验证码图片：/admin/captcha
成功后 alert 提示“登录成功”并跳转 /admin/index。
"""
from selenium.webdriver.common.by import By

from common.base_page import BasePage
from common.captcha_helper import CaptchaHelper
from config.config import BASE_URL, CAPTCHA_MAX_RETRY


class AdminLoginPage(BasePage):
    URL = BASE_URL + "/admin/login"

    USERNAME_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.NAME, "password")
    CODE_INPUT = (By.NAME, "code")
    CAPTCHA_IMG = (By.CSS_SELECTOR, ".captcha-box img")
    SUBMIT_BTN = (By.CSS_SELECTOR, "#loginForm button")

    def load(self):
        self.open(self.URL)
        return self

    def fill_form(self, username: str, password: str, code: str):
        self.input_text(self.USERNAME_INPUT, username)
        self.input_text(self.PASSWORD_INPUT, password)
        self.input_text(self.CODE_INPUT, code)

    def submit(self):
        self.click(self.SUBMIT_BTN)

    def login_with_captcha(self, username: str, password: str,
                           max_retry: int = CAPTCHA_MAX_RETRY) -> str:
        """带验证码识别的登录：识别错误会自动刷新验证码并重试。

        返回最后一次 alert 弹窗的文本。
        """
        alert_text = ""
        for i in range(1, max_retry + 1):
            self.logger.info("第 %s 次尝试管理员登录：%s", i, username)
            captcha_img = self.find_element(self.CAPTCHA_IMG)
            code = CaptchaHelper.recognize(captcha_img)
            self.fill_form(username, password, code)
            self.submit()
            alert_text = self.get_alert_text_and_accept()
            if alert_text == "登录成功":
                return alert_text
            if "验证码" not in alert_text:
                # 密码错误 / 账号不存在等业务错误，重试没有意义
                return alert_text
            if i < max_retry:
                # 验证码错误：重新加载登录页换一张验证码，避免与前端异步刷新产生会话竞争
                self.load()
        return alert_text

