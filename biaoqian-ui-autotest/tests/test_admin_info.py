# -*- coding: utf-8 -*-
"""信息管理用例（/admin/info/list、/admin/info/add、/admin/info/edit/{id}）。

覆盖点：列表结构与分页、标题关键字检索、无结果检索、按分类筛选、
表单元素、编辑回显、新增-检索-删除闭环（含数据清理）。
"""
import time

import pytest

from pages.admin_info_page import AdminInfoListPage

EXPECTED_HEADERS = ["ID", "标题", "分类", "标签", "浏览量", "状态", "创建时间", "操作"]
PAGE_SIZE = 10  # AdminInfoController: infoService.findAll(page, 10, ...)


def _unique_title() -> str:
    return f"自动化测试信息_{int(time.time() * 1000)}"


@pytest.mark.admin
def test_info_list_page(admin_home):
    """信息列表页：标题、表头、分页大小、至少有一条初始化数据。"""
    page = AdminInfoListPage(admin_home.driver).load()
    assert AdminInfoListPage.EXPECTED_TITLE in page.get_title()
    assert page.table_headers() == EXPECTED_HEADERS
    assert 1 <= page.table_row_count() <= PAGE_SIZE


@pytest.mark.admin
def test_info_search_by_keyword(admin_home):
    """按标题关键字检索，返回结果的所有标题都包含关键字。"""
    page = AdminInfoListPage(admin_home.driver).load()
    page.search(keyword="Python")
    titles = page.titles()
    assert titles, "关键字 Python 应能检索到初始化信息"
    assert all("Python" in title for title in titles), titles


@pytest.mark.admin
def test_info_search_no_result(admin_home):
    """检索不存在的关键字时，表格没有任何数据行。"""
    page = AdminInfoListPage(admin_home.driver).load()
    page.search(keyword="no_such_title_9527")
    assert page.table_row_count() == 0


@pytest.mark.admin
def test_info_filter_by_category(admin_home):
    """按分类筛选后，结果全部属于该分类。"""
    page = AdminInfoListPage(admin_home.driver).load()
    page.search(category="技术文章")
    categories = page.categories()
    assert categories, "分类“技术文章”下应有初始化信息"
    assert set(categories) == {"技术文章"}, categories


@pytest.mark.admin
def test_info_add_page_elements(admin_home):
    """新增信息表单：标题、分类、标签、封面、内容、状态下拉与保存按钮齐全。"""
    page = AdminInfoListPage(admin_home.driver).load()
    form = page.open_add()

    assert "新增信息" in form.get_title()
    assert form.heading() == "新增信息"
    assert form.is_element_present(form.TITLE_INPUT)
    assert form.get_option_texts(form.CATEGORY_SELECT)[0] == "请选择分类"
    assert form.get_option_texts(form.STATUS_SELECT) == ["发布", "草稿"]
    assert len(form.find_elements_now(form.TAG_CHECKBOXES)) >= 1, "标签复选框应来自标签表"
    assert form.is_element_present(form.CONTENT_TEXTAREA)
    assert form.is_element_present(form.SAVE_BTN)
    assert form.is_element_present(form.RETURN_LINK)


@pytest.mark.admin
def test_info_edit_page_prefilled(admin_home):
    """编辑已有信息时，标题与分类回显正确。"""
    page = AdminInfoListPage(admin_home.driver).load()
    rows = [row for row in page.table_rows() if row[AdminInfoListPage.COL_CATEGORY] not in ("", "-")]
    assert rows, "应有带分类的初始化信息可供编辑"
    title = rows[0][AdminInfoListPage.COL_TITLE]
    category = rows[0][AdminInfoListPage.COL_CATEGORY]

    form = page.edit_by_title(title)
    assert "编辑信息" in form.get_title()
    assert form.heading() == "编辑信息"
    assert form.get_attribute(form.TITLE_INPUT, "value") == title
    assert form.get_selected_option_text(form.CATEGORY_SELECT) == category


@pytest.mark.admin
def test_info_create_and_delete(admin_home):
    """新增信息 -> 列表可检索到 -> 详情（分类/标签/状态）正确 -> 删除后检索不到。"""
    title = _unique_title()
    page = AdminInfoListPage(admin_home.driver).load()

    form = page.open_add()
    form.fill(title=title, category="技术文章", content="自动化测试创建的内容",
              tag_names=["Java", "重要"], status="发布")
    assert form.save() == "保存成功"

    page = AdminInfoListPage(admin_home.driver)
    page.wait_url_contains("/admin/info/list")
    page.wait_table_present()
    try:
        page.search(keyword=title)
        assert page.titles() == [title]

        row = page.table_rows()[0]
        assert row[AdminInfoListPage.COL_CATEGORY] == "技术文章"
        assert row[AdminInfoListPage.COL_STATUS] == "已发布"
        assert "Java" in row[AdminInfoListPage.COL_TAGS]
        assert "重要" in row[AdminInfoListPage.COL_TAGS]
    finally:
        confirm_text, result_text = page.delete_by_title(title)
    assert "确定要删除吗" in confirm_text
    assert result_text == "删除成功"

    page.search(keyword=title)
    assert page.table_row_count() == 0, "删除后不应再检索到该信息"
