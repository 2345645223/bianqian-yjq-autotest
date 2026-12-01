# -*- coding: utf-8 -*-
"""管理员登录相关用例。

覆盖点：
    1. 页面元素 / 密码框掩码（安全）
    2. 验证码错误、密码错误、账号不存在（异常分支）
    3. 必填校验（空表单不能提交）
    4. 验证码点击刷新
    5. 正确账号登录进入后台首页
"""
import pytest

from config.config import ADMIN_PASSWORD, ADMIN_USERNAME
from pages.admin_login_page import AdminLoginPage


@pytest.mark.admin
def test_admin_login_page_elements(driver):
    """管理员登录页正常加载。"""
    page = AdminLoginPage(driver).load()
    assert "管理员登录" in page.get_title()
    assert page.is_element_present(page.USERNAME_INPUT)
    assert page.is_element_present(page.PASSWORD_INPUT)
    assert page.is_element_present(page.CODE_INPUT)
    assert page.is_element_present(page.CAPTCHA_IMG)
    assert page.is_element_present(page.SUBMIT_BTN)


@pytest.mark.admin
def test_admin_login_wrong_captcha(driver):
    """验证码错误时，提示“验证码错误”。"""
    page = AdminLoginPage(driver).load()
    page.fill_form(ADMIN_USERNAME, ADMIN_PASSWORD, "0000")
    page.submit()
    alert_text = page.get_alert_text_and_accept()
    assert alert_text == "验证码错误"


@pytest.mark.admin
def test_admin_login_wrong_password(driver):
    """验证码正确但密码错误时，提示“用户名或密码错误”，且停留在登录页。"""
    page = AdminLoginPage(driver).load()
    alert_text = page.login_with_captcha(ADMIN_USERNAME, "wrong_admin_pwd_123")
    assert alert_text == "用户名或密码错误"
    assert "/admin/login" in page.get_current_url()


@pytest.mark.admin
def test_admin_login_unknown_user(driver):
    """不存在的管理员账号：提示“用户名或密码错误”（不泄露账号是否存在）。"""
    page = AdminLoginPage(driver).load()
    alert_text = page.login_with_captcha("no_such_admin_9527", ADMIN_PASSWORD)
    assert alert_text == "用户名或密码错误"


@pytest.mark.admin
@pytest.mark.security
def test_admin_password_input_masked(driver):
    """密码框必须是 password 类型，明文不可见。"""
    page = AdminLoginPage(driver).load()
    assert page.get_attribute(page.PASSWORD_INPUT, "type") == "password"


@pytest.mark.admin
def test_admin_captcha_refresh_on_click(driver):
    """点击验证码图片会重新请求 /admin/captcha，图片地址发生变化。"""
    page = AdminLoginPage(driver).load()
    image = page.find_element(page.CAPTCHA_IMG)
    src_before = image.get_attribute("src")
    image.click()
    page.wait.until(
        lambda d: d.find_element(*page.CAPTCHA_IMG).get_attribute("src") != src_before)
    assert page.get_attribute(page.CAPTCHA_IMG, "src") != src_before


@pytest.mark.admin
def test_admin_login_empty_form_blocked(driver):
    """用户名/密码/验证码均为空时，浏览器必填校验拦截提交，不发起请求。"""
    page = AdminLoginPage(driver).load()
    page.click(page.SUBMIT_BTN)
    page.sleep(0.5)
    assert not page.is_alert_present(0.5), "空表单不应出现任何服务端提示"
    assert "/admin/login" in page.get_current_url()
    assert page.execute_script(
        "return document.getElementById('loginForm').checkValidity();") is False


@pytest.mark.smoke
@pytest.mark.admin
def test_admin_login_success(driver):
    """管理员登录成功，跳转管理后台首页。"""
    page = AdminLoginPage(driver).load()
    alert_text = page.login_with_captcha(ADMIN_USERNAME, ADMIN_PASSWORD)
    assert alert_text == "登录成功", "管理员登录失败，请检查账号密码或验证码识别"

    page.wait_url_contains("/admin/index")
    assert "/admin/index" in page.get_current_url()
    assert "管理后台" in page.get_title()
