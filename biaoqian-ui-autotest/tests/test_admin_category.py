# -*- coding: utf-8 -*-
"""分类管理用例（/admin/category/list、/admin/category/add、/admin/category/edit/{id}）。

覆盖点：列表结构、新增表单默认值、编辑回显、新增-删除闭环。
"""
import time

import pytest

from pages.admin_category_page import AdminCategoryListPage

EXPECTED_HEADERS = ["ID", "名称", "描述", "排序", "信息数量", "创建时间", "操作"]


def _unique_category() -> str:
    return f"自动化分类_{int(time.time() * 1000)}"


@pytest.mark.admin
def test_category_list_page(admin_home):
    """分类列表：表头与初始化分类存在。"""
    page = AdminCategoryListPage(admin_home.driver).load()
    assert AdminCategoryListPage.EXPECTED_TITLE in page.get_title()
    assert page.table_headers() == EXPECTED_HEADERS
    names = page.names()
    assert {"技术文章", "学习资源", "校园活动", "通知公告"} <= set(names), names


@pytest.mark.admin
def test_category_add_page_elements(admin_home):
    """新增分类表单：名称、描述、排序默认值 0、保存与返回按钮存在。"""
    page = AdminCategoryListPage(admin_home.driver).load()
    form = page.open_add()

    assert "新增分类" in form.get_title()
    assert form.heading() == "新增分类"
    assert form.get_attribute(form.NAME_INPUT, "value") == ""
    assert form.get_attribute(form.SORT_INPUT, "value") == "0"
    assert form.is_element_present(form.DESCRIPTION_TEXTAREA)
    assert form.is_element_present(form.SAVE_BTN)
    assert form.is_element_present(form.RETURN_LINK)


@pytest.mark.admin
def test_category_edit_page_prefilled(admin_home):
    """编辑分类时名称、描述、排序回显正确。"""
    page = AdminCategoryListPage(admin_home.driver).load()
    form = page.edit_by_name("技术文章")
    assert "编辑分类" in form.get_title()
    assert form.heading() == "编辑分类"
    assert form.get_attribute(form.NAME_INPUT, "value") == "技术文章"
    assert form.get_attribute(form.DESCRIPTION_TEXTAREA, "value") == "技术相关的文章资料"
    assert form.get_attribute(form.SORT_INPUT, "value") == "1"


@pytest.mark.admin
def test_category_create_and_delete(admin_home):
    """新增分类 -> 列表出现且描述/排序正确 -> 删除后消失。"""
    name = _unique_category()
    description = "自动化测试创建的分类"
    page = AdminCategoryListPage(admin_home.driver).load()
    form = page.open_add()
    form.fill(name=name, description=description, sort_order="99")
    assert form.save() == "保存成功"

    page = AdminCategoryListPage(admin_home.driver)
    page.wait_url_contains("/admin/category/list")
    page.wait_table_present()
    try:
        page.wait_rows_contain(name)
        row = page.table_rows()[page.row_index_of(name)]
        assert row[AdminCategoryListPage.COL_DESC] == description
        assert row[AdminCategoryListPage.COL_SORT] == "99"
        assert row[AdminCategoryListPage.COL_COUNT] == "0", "新分类下不应有信息"
    finally:
        confirm_text, result_text = page.delete_by_name(name)
    assert "确定要删除吗" in confirm_text
    assert result_text == "删除成功"
    assert name not in page.names(), "删除后列表中不应再有该分类"
