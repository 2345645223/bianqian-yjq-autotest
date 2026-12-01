# -*- coding: utf-8 -*-
"""首页相关用例。"""
import pytest

from pages.home_page import HomePage


@pytest.mark.smoke
def test_home_title(driver):
    """首页可以正常打开，标题正确。"""
    page = HomePage(driver).load()
    assert page.EXPECTED_TITLE in page.get_title()


@pytest.mark.smoke
def test_home_has_login_and_register_links(driver):
    """首页包含“登录”“注册”入口。"""
    page = HomePage(driver).load()
    assert page.is_element_present(page.LOGIN_LINK)
    assert page.is_element_present(page.REGISTER_LINK)


def test_jump_to_user_login(driver):
    """点击首页“登录”跳转到用户登录页。"""
    page = HomePage(driver).load()
    page.click_login()
    page.wait_url_contains("/user/login")
    assert "/user/login" in page.get_current_url()


def test_jump_to_register(driver):
    """点击首页“注册”跳转到注册页。"""
    page = HomePage(driver).load()
    page.click_register()
    page.wait_url_contains("/user/register")
    assert "/user/register" in page.get_current_url()
