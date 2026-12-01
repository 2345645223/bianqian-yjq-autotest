# -*- coding: utf-8 -*-
"""操作日志（templates/admin/log/list.html）

后台的增删改都会写入 operation_log 表（后端 OperationLogService），
这里用于验证“管理员操作 -> 日志留痕”的闭环。
"""
from selenium.webdriver.common.by import By

from config.config import BASE_URL
from pages.admin_base_page import AdminBasePage


class AdminLogPage(AdminBasePage):
    URL = BASE_URL + "/admin/log/list"
    EXPECTED_TITLE = "操作日志"

    # 表格列下标
    COL_ID, COL_OPERATION, COL_MODULE, COL_CONTENT, COL_IP, COL_TIME = range(6)

    def load(self):
        self.open(self.URL)
        self.wait_table_present()
        return self

    def operations(self) -> list:
        return self.column_values(self.COL_OPERATION)

    def modules(self) -> list:
        return self.column_values(self.COL_MODULE)

    def contents(self) -> list:
        return self.column_values(self.COL_CONTENT)

    def rows_containing(self, text: str) -> list:
        return [row for row in self.table_rows() if any(text in cell for cell in row)]
