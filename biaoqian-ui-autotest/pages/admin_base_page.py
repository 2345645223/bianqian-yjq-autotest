# -*- coding: utf-8 -*-
"""管理后台页面基类：后台所有页面共用的“顶部栏 + 左侧菜单 + 内容区表格”布局。

后台模板统一结构（templates/admin/**/*.html）：
    .header h1                       标题“信息管理系统 - 管理后台”
    .header .user span               当前登录管理员昵称
    .header a[href=/admin/logout]    退出
    .sidebar a                       首页 / 信息管理 / 分类管理 / 标签管理 / 操作日志
    .content                         内容区（列表页含 .toolbar + table）
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from common.base_page import BasePage
from config.config import DEFAULT_TIMEOUT


class AdminBasePage(BasePage):
    # ---------- 通用布局 ----------
    HEADER_TITLE = (By.CSS_SELECTOR, ".header h1")
    NICKNAME = (By.CSS_SELECTOR, ".header .user span")
    LOGOUT_LINK = (By.CSS_SELECTOR, ".header a[href='/admin/logout']")
    SIDEBAR_LINKS = (By.CSS_SELECTOR, ".sidebar a")
    CONTENT = (By.CSS_SELECTOR, ".content")

    # ---------- 列表页表格 ----------
    TABLE = (By.CSS_SELECTOR, ".content table")
    TABLE_HEADERS = (By.CSS_SELECTOR, ".content table thead th")
    TABLE_ROWS = (By.CSS_SELECTOR, ".content table tbody tr")
    ADD_LINK = (By.CSS_SELECTOR, ".content .toolbar a.btn-success")

    # 左侧菜单：名称 -> 路径
    MODULES = {
        "首页": "/admin/index",
        "信息管理": "/admin/info/list",
        "分类管理": "/admin/category/list",
        "标签管理": "/admin/tag/list",
        "操作日志": "/admin/log/list",
    }

    # ---------- 顶部栏 / 菜单 ----------
    def header_text(self) -> str:
        return self.get_text(self.HEADER_TITLE)

    def nickname(self) -> str:
        return self.get_text(self.NICKNAME)

    def sidebar_items(self) -> list:
        return self.get_texts(self.SIDEBAR_LINKS)

    def sidebar_link(self, name: str) -> tuple:
        return (By.XPATH,
                f"//div[contains(@class,'sidebar')]//a[normalize-space(.)='{name}']")

    def open_module(self, name: str):
        """点击左侧菜单进入指定模块，并等待 URL 变化。"""
        self.click(self.sidebar_link(name))
        self.wait_url_contains(self.MODULES[name])
        return self

    def logout(self):
        """点击顶部“退出”，回到管理员登录页。"""
        self.click(self.LOGOUT_LINK)
        self.wait_url_contains("/admin/login")

    # ---------- 表格读取 ----------
    def wait_table_present(self, timeout: int = None):
        WebDriverWait(self.driver, timeout or DEFAULT_TIMEOUT).until(
            EC.presence_of_element_located(self.TABLE))

    def table_headers(self) -> list:
        return self.get_texts(self.TABLE_HEADERS)

    def table_rows(self) -> list:
        """返回表格所有数据行，每行是各单元格文本组成的列表。"""
        rows = []
        for tr in self.find_elements_now(self.TABLE_ROWS):
            cells = [td.text.strip() for td in tr.find_elements(By.TAG_NAME, "td")]
            if cells:
                rows.append(cells)
        return rows

    def table_row_count(self) -> int:
        return len(self.table_rows())

    def column_values(self, index: int) -> list:
        """取某一列的所有值，index 从 0 开始。"""
        return [row[index] for row in self.table_rows() if len(row) > index]

    def row_index_of(self, text: str, column: int = None):
        """按单元格文本找行号；column 为空时在整行内查找。找不到返回 None。"""
        for i, row in enumerate(self.table_rows()):
            cells = [row[column]] if column is not None and column < len(row) else row
            if any(text == cell for cell in cells):
                return i
        return None

    def wait_rows_contain(self, text: str, timeout: int = None):
        """等待表格中出现包含指定文本的数据行（保存 / 删除后的刷新场景）。"""
        return WebDriverWait(self.driver, timeout or DEFAULT_TIMEOUT).until(
            lambda d: any(text in " ".join(row) for row in self.table_rows()))

    def row_button(self, row_text: str, button_text: str) -> tuple:
        """定位“包含指定单元格文本的数据行”里的按钮/链接。

        后台列表页每行都有“编辑 / 删除”，用行内文本定位可以避免依赖 ID 顺序。
        """
        return (By.XPATH,
                f"//table//tbody/tr[.//td[normalize-space(.)='{row_text}']]"
                f"//*[self::a or self::button][normalize-space(.)='{button_text}']")

    def click_row_button(self, row_text: str, button_text: str):
        self.click(self.row_button(row_text, button_text))

    # ---------- 删除确认 ----------
    def confirm_delete(self, row_text: str):
        """点击行内“删除”并确认，返回 (确认框文本, 结果弹窗文本)。

        后台删除统一流程：confirm('确定要删除吗？...') -> fetch 删除 -> alert('删除成功') -> reload
        """
        table = self.find_element(self.TABLE)
        self.click_row_button(row_text, "删除")
        confirm_text = self.get_alert_text_and_accept()
        result_text = self.get_alert_text_and_accept()
        if result_text == "删除成功":
            # 删除成功后页面会 location.reload()，等旧表格失效再读新数据
            WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(EC.staleness_of(table))
            self.wait_table_present()
        return confirm_text, result_text

    def cancel_delete(self, row_text: str) -> str:
        """点击行内“删除”后点“取消”，返回确认框文本（不产生数据变更）。"""
        self.click_row_button(row_text, "删除")
        return self.dismiss_alert()
