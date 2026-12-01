# -*- coding: utf-8 -*-
"""用户登录相关用例。"""
import pytest
from selenium.webdriver.common.by import By

from config.config import USER_PASSWORD, USER_USERNAME
from pages.user_login_page import UserLoginPage


@pytest.mark.user
def test_user_login_page_elements(driver):
    """登录页正常加载，用户名/密码/验证码输入框和登录按钮存在。"""
    page = UserLoginPage(driver).load()
    assert "用户登录" in page.get_title()
    assert page.is_element_present(page.USERNAME_INPUT)
    assert page.is_element_present(page.PASSWORD_INPUT)
    assert page.is_element_present(page.CODE_INPUT)
    assert page.is_element_present(page.CAPTCHA_IMG)
    assert page.is_element_present(page.SUBMIT_BTN)


@pytest.mark.user
def test_user_login_wrong_captcha(driver):
    """验证码错误时，弹窗提示“验证码错误”。"""
    page = UserLoginPage(driver).load()
    page.fill_form(USER_USERNAME, USER_PASSWORD, "0000")
    page.submit()
    alert_text = page.get_alert_text_and_accept()
    assert alert_text == "验证码错误"


@pytest.mark.user
def test_user_login_wrong_password(driver):
    """验证码正确但密码错误时，提示“用户名或密码错误”（验证码识别通过自动重试）。"""
    page = UserLoginPage(driver).load()
    alert_text = page.login_with_captcha(USER_USERNAME, "wrong_pwd_123")
    assert alert_text == "用户名或密码错误"


@pytest.mark.smoke
@pytest.mark.user
def test_user_login_success(driver):
    """正确账号密码 + 验证码 OCR 识别，登录成功并跳回首页。"""
    page = UserLoginPage(driver).load()
    alert_text = page.login_with_captcha(USER_USERNAME, USER_PASSWORD)
    assert alert_text == "登录成功", "未能成功登录，请检查账号密码或验证码识别"

    # 成功后 JS 跳转首页，导航栏出现“退出”入口
    page.wait_url_contains("/")
    logout_link = (By.XPATH, "//a[@href='/user/logout']")
    assert page.is_element_present(logout_link), "登录后首页未出现退出入口"
