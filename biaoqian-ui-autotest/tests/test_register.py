# -*- coding: utf-8 -*-
"""注册页相关用例。"""
import time

import pytest

from pages.register_page import RegisterPage


@pytest.mark.register
def test_register_page_elements(driver):
    """注册页正常加载，各字段与注册按钮存在。"""
    page = RegisterPage(driver).load()
    assert "用户注册" in page.get_title()
    for locator in (page.USERNAME_INPUT, page.PASSWORD_INPUT, page.NICKNAME_INPUT,
                    page.EMAIL_INPUT, page.PHONE_INPUT, page.CODE_INPUT,
                    page.SUBMIT_BTN):
        assert page.is_element_present(locator)


@pytest.mark.register
def test_register_jump_to_login(driver):
    """点击“已有账号？去登录”跳转到登录页。"""
    page = RegisterPage(driver).load()
    page.click(page.LOGIN_LINK)
    page.wait_url_contains("/user/login")
    assert "/user/login" in page.get_current_url()


@pytest.mark.register
def test_register_success(driver):
    """填写新用户名并通过验证码识别，注册成功后跳转登录页。"""
    page = RegisterPage(driver).load()
    unique_name = f"uitest{int(time.time())}"
    alert_text = page.register_with_captcha(
        username=unique_name,
        password="123456",
        nickname="自动化测试用户",
        email=f"{unique_name}@test.com",
    )
    assert alert_text == "注册成功，请登录", "注册未成功"
    page.wait_url_contains("/user/login")
    assert "/user/login" in page.get_current_url()
