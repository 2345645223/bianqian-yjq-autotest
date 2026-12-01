# -*- coding: utf-8 -*-
"""标签管理用例（/admin/tag/list、/admin/tag/add、/admin/tag/edit/{id}）。

覆盖点：列表结构、新增表单默认值、编辑回显、新增-删除闭环、删除取消不改数据。
"""
import time

import pytest

from pages.admin_tag_page import AdminTagListPage

EXPECTED_HEADERS = ["ID", "名称", "颜色", "预览", "信息数量", "创建时间", "操作"]


def _unique_tag() -> str:
    return f"自动化标签_{int(time.time() * 1000)}"


@pytest.mark.admin
def test_tag_list_page(admin_home):
    """标签列表：表头、颜色格式、初始化标签存在。"""
    page = AdminTagListPage(admin_home.driver).load()
    assert AdminTagListPage.EXPECTED_TITLE in page.get_title()
    assert page.table_headers() == EXPECTED_HEADERS

    names = page.names()
    assert {"Java", "Python", "前端"} <= set(names), names
    assert all(color.startswith("#") for color in page.colors()), page.colors()


@pytest.mark.admin
def test_tag_add_page_elements(admin_home):
    """新增标签表单：名称为空、颜色默认 #3498db、保存与返回按钮存在。"""
    page = AdminTagListPage(admin_home.driver).load()
    form = page.open_add()

    assert "新增标签" in form.get_title()
    assert form.heading() == "新增标签"
    assert form.get_attribute(form.NAME_INPUT, "value") == ""
    assert form.get_attribute(form.COLOR_INPUT, "value").lower() == "#3498db"
    assert form.is_element_present(form.SAVE_BTN)
    assert form.is_element_present(form.RETURN_LINK)


@pytest.mark.admin
def test_tag_edit_page_prefilled(admin_home):
    """编辑标签时名称与颜色回显正确。"""
    page = AdminTagListPage(admin_home.driver).load()
    form = page.edit_by_name("Java")
    assert "编辑标签" in form.get_title()
    assert form.heading() == "编辑标签"
    assert form.get_attribute(form.NAME_INPUT, "value") == "Java"
    assert form.get_attribute(form.COLOR_INPUT, "value").lower() == "#ff6b6b"


@pytest.mark.admin
def test_tag_create_and_delete(admin_home):
    """新增标签 -> 列表出现且颜色/引用数为 0 -> 删除后消失。"""
    name = _unique_tag()
    page = AdminTagListPage(admin_home.driver).load()
    form = page.open_add()
    form.fill_name(name).set_color("#00b894")
    assert form.save() == "保存成功"

    page = AdminTagListPage(admin_home.driver)
    page.wait_url_contains("/admin/tag/list")
    page.wait_table_present()
    try:
        page.wait_rows_contain(name)
        row = page.table_rows()[page.row_index_of(name)]
        assert row[AdminTagListPage.COL_COLOR].lower() == "#00b894"
        assert row[AdminTagListPage.COL_COUNT] == "0", "新标签不应被信息引用"
    finally:
        confirm_text, result_text = page.delete_by_name(name)
    assert "确定要删除吗" in confirm_text
    assert result_text == "删除成功"
    assert name not in page.names(), "删除后列表中不应再有该标签"


@pytest.mark.admin
def test_tag_delete_cancel(admin_home):
    """删除确认框点“取消”时，标签数据保持不变。"""
    page = AdminTagListPage(admin_home.driver).load()
    target = page.names()[0]
    confirm_text = page.cancel_delete_by_name(target)
    assert "确定要删除吗" in confirm_text
    assert target in page.names(), "取消删除后标签应仍然存在"
