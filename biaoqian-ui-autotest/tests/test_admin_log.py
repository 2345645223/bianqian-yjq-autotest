# -*- coding: utf-8 -*-
"""操作日志用例（/admin/log/list）。

管理员对标签做“新增 + 删除”后，操作日志中应出现对应留痕，
以此验证“后台操作 -> 日志记录”的闭环（后端 OperationLogService）。
"""
import time

import pytest

from pages.admin_log_page import AdminLogPage
from pages.admin_tag_page import AdminTagListPage

EXPECTED_HEADERS = ["ID", "操作", "模块", "内容", "IP地址", "操作时间"]


@pytest.mark.admin
def test_log_list_page(admin_home):
    """日志列表页：标题与表头正确。"""
    page = AdminLogPage(admin_home.driver).load()
    assert AdminLogPage.EXPECTED_TITLE in page.get_title()
    assert page.table_headers() == EXPECTED_HEADERS


@pytest.mark.admin
def test_log_records_tag_operation(admin_home):
    """新增并删除一个标签后，日志中能查到“新增/删除 + 标签管理 + 标签名”。"""
    tag_name = f"日志验证标签_{int(time.time() * 1000)}"
    tag_page = AdminTagListPage(admin_home.driver).load()
    form = tag_page.open_add()
    form.fill_name(tag_name)
    assert form.save() == "保存成功"

    tag_page = AdminTagListPage(admin_home.driver)
    tag_page.wait_url_contains("/admin/tag/list")
    tag_page.wait_table_present()
    tag_page.wait_rows_contain(tag_name)
    confirm_text, result_text = tag_page.delete_by_name(tag_name)
    assert "确定要删除吗" in confirm_text
    assert result_text == "删除成功"

    log_page = AdminLogPage(admin_home.driver).load()
    rows = log_page.rows_containing(tag_name)
    assert rows, f"操作日志中未找到与标签 {tag_name} 相关的记录"

    contents = [row[AdminLogPage.COL_CONTENT] for row in rows]
    modules = [row[AdminLogPage.COL_MODULE] for row in rows]
    operations = [row[AdminLogPage.COL_OPERATION] for row in rows]
    assert any("新增标签" in content for content in contents), contents
    assert any("删除标签" in content for content in contents), contents
    assert set(modules) == {"标签管理"}, modules
    assert {"新增", "删除"} <= set(operations), operations

    # IP 列有值（request.getRemoteAddr()），时间列格式为 yyyy-MM-dd HH:mm:ss
    assert all(row[AdminLogPage.COL_IP] for row in rows)
    assert len(rows[0][AdminLogPage.COL_TIME]) == 19
