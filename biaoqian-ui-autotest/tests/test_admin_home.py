# -*- coding: utf-8 -*-
"""管理后台首页（/admin/index）与后台导航用例。

覆盖点：欢迎区、左侧菜单、4 个统计卡片、统计数与列表条数一致性、逐菜单跳转、退出登录。
"""
import pytest

from config.config import (ADMIN_BACKEND_TITLE, ADMIN_HEADER_TITLE, ADMIN_MODULES,
                           ADMIN_NICKNAME, ADMIN_SEED_MIN_CATEGORY,
                           ADMIN_SEED_MIN_INFO, ADMIN_SEED_MIN_TAG,
                           ADMIN_SEED_MIN_USER)
from pages.admin_category_page import AdminCategoryListPage
from pages.admin_tag_page import AdminTagListPage


@pytest.mark.admin
def test_admin_home_page(admin_home):
    """后台首页展示欢迎语、系统标题和管理员昵称。"""
    page = admin_home.load()
    assert ADMIN_BACKEND_TITLE in page.get_title()
    assert ADMIN_HEADER_TITLE in page.header_text()
    assert ADMIN_NICKNAME == page.nickname(), "顶部栏应显示登录管理员的昵称"
    assert "欢迎使用信息管理系统" in page.welcome_text()


@pytest.mark.admin
def test_admin_sidebar_menus(admin_home):
    """左侧菜单固定为 5 个管理模块，顺序正确。"""
    assert admin_home.sidebar_items() == ADMIN_MODULES


@pytest.mark.admin
def test_admin_statistics_cards(admin_home):
    """4 个统计卡片：信息 / 分类 / 标签 / 用户总数，数值非负且不少于初始化数据。"""
    stats = admin_home.stat_items()
    assert list(stats.keys()) == ["信息总数", "分类总数", "标签总数", "用户总数"]
    assert all(value >= 0 for value in stats.values()), stats
    assert stats["信息总数"] >= ADMIN_SEED_MIN_INFO, stats
    assert stats["分类总数"] >= ADMIN_SEED_MIN_CATEGORY, stats
    assert stats["标签总数"] >= ADMIN_SEED_MIN_TAG, stats
    assert stats["用户总数"] >= ADMIN_SEED_MIN_USER, stats


@pytest.mark.admin
def test_admin_sidebar_navigation(admin_home):
    """逐个点击左侧菜单，校验跳转后的 URL 与页面标题。"""
    expected = {
        "信息管理": ("/admin/info/list", "信息管理"),
        "分类管理": ("/admin/category/list", "分类管理"),
        "标签管理": ("/admin/tag/list", "标签管理"),
        "操作日志": ("/admin/log/list", "操作日志"),
        "首页": ("/admin/index", ADMIN_BACKEND_TITLE),
    }
    for module, (path, title) in expected.items():
        admin_home.open_module(module)
        assert path in admin_home.get_current_url(), f"点击“{module}”后 URL 不正确"
        assert title in admin_home.get_title(), f"点击“{module}”后标题不正确"


@pytest.mark.admin
def test_admin_statistics_match_list_pages(admin_home):
    """首页统计的分类数 / 标签数与对应列表页的实际条数一致（数据一致性）。"""
    stats = admin_home.stat_items()
    category_count = AdminCategoryListPage(admin_home.driver).load().table_row_count()
    tag_count = AdminTagListPage(admin_home.driver).load().table_row_count()
    assert stats["分类总数"] == category_count, "首页分类总数与分类列表条数不一致"
    assert stats["标签总数"] == tag_count, "首页标签总数与标签列表条数不一致"


@pytest.mark.admin
@pytest.mark.smoke
def test_admin_logout(admin_home):
    """点击退出后回到管理员登录页。"""
    admin_home.logout()
    assert "/admin/login" in admin_home.get_current_url()
    assert "管理员登录" in admin_home.get_title()
