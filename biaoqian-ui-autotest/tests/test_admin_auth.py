# -*- coding: utf-8 -*-
"""管理后台权限相关用例。

补充说明：被测系统（biaoqian）的 WebConfig 只注册了 /uploads/** 静态资源映射，
没有注册登录拦截器，因此“页面级”鉴权缺失——未登录也能直接打开 /admin/index；
但“写接口级”鉴权是有的：AdminTagController/AdminCategoryController/AdminInfoController
的 save、delete 方法都会校验 session 中的 admin 对象，未登录返回“请先登录”。

test_admin_backend_requires_login 按“应有行为”编写并标记为 xfail：
缺陷修复后该用例会自动变成 XPASS，用于跟踪回归。
"""
import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config.config import BASE_URL, USER_PASSWORD, USER_USERNAME
from pages.admin_tag_page import AdminTagFormPage
from pages.user_login_page import UserLoginPage


@pytest.mark.admin
@pytest.mark.security
@pytest.mark.xfail(reason="已知缺陷：WebConfig 未注册登录拦截器，未登录可直接访问 /admin/index",
                   strict=False)
def test_admin_backend_requires_login(driver):
    """未登录直接访问后台首页，应被重定向到管理员登录页。"""
    driver.get(BASE_URL + "/admin/index")
    assert "/admin/login" in driver.current_url


@pytest.mark.admin
@pytest.mark.security
def test_admin_write_api_rejected_without_login(driver):
    """未登录调用后台保存接口，服务端应拒绝并提示“请先登录”。"""
    form = AdminTagFormPage(driver)
    form.open(BASE_URL + "/admin/tag/add")
    form.find_element(form.FORM)
    form.fill_name(f"未登录提交_{int(time.time())}")
    assert form.save() == "请先登录"


@pytest.mark.admin
@pytest.mark.security
def test_normal_user_cannot_write_admin_data(driver):
    """普通用户（user1）登录后直接访问后台保存接口，仍应被拒绝（越权防护）。"""
    login = UserLoginPage(driver).load()
    assert login.login_with_captcha(USER_USERNAME, USER_PASSWORD) == "登录成功"
    WebDriverWait(driver, 10).until(
        lambda d: d.find_elements(By.XPATH, "//a[@href='/user/logout']"))

    form = AdminTagFormPage(driver)
    form.open(BASE_URL + "/admin/tag/add")
    form.find_element(form.FORM)
    form.fill_name(f"越权提交_{int(time.time())}")
    assert form.save() == "请先登录"
