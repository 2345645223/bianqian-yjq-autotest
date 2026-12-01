# -*- coding: utf-8 -*-
"""分类管理（templates/admin/category/list.html、templates/admin/category/form.html）

列表页：分类名称、描述、排序、信息数量，支持编辑 / 删除。
表单页：名称 + 描述 + 排序；保存后 alert('保存成功') 跳回列表。
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import BASE_URL, DEFAULT_TIMEOUT
from pages.admin_base_page import AdminBasePage


class AdminCategoryListPage(AdminBasePage):
    URL = BASE_URL + "/admin/category/list"
    EXPECTED_TITLE = "分类管理"

    ADD_LINK = (By.CSS_SELECTOR, ".toolbar a.btn-success")

    # 表格列下标
    COL_ID, COL_NAME, COL_DESC, COL_SORT, COL_COUNT, COL_TIME, COL_OP = range(7)

    def load(self):
        self.open(self.URL)
        self.wait_table_present()
        return self

    def names(self) -> list:
        return self.column_values(self.COL_NAME)

    def descriptions(self) -> list:
        return self.column_values(self.COL_DESC)

    def open_add(self):
        self.click(self.ADD_LINK)
        self.find_element(AdminCategoryFormPage.FORM)
        return AdminCategoryFormPage(self.driver)

    def edit_by_name(self, name: str):
        self.click_row_button(name, "编辑")
        self.find_element(AdminCategoryFormPage.FORM)
        return AdminCategoryFormPage(self.driver)

    def delete_by_name(self, name: str):
        return self.confirm_delete(name)

    def cancel_delete_by_name(self, name: str) -> str:
        return self.cancel_delete(name)


class AdminCategoryFormPage(AdminBasePage):
    """新增 / 编辑分类表单页。"""

    FORM = (By.CSS_SELECTOR, "#categoryForm")
    HEADING = (By.CSS_SELECTOR, ".form-box h2")
    NAME_INPUT = (By.NAME, "name")
    DESCRIPTION_TEXTAREA = (By.NAME, "description")
    SORT_INPUT = (By.NAME, "sortOrder")
    SAVE_BTN = (By.CSS_SELECTOR, "#categoryForm button[type='submit']")
    RETURN_LINK = (By.CSS_SELECTOR, "#categoryForm a.btn-secondary")

    def heading(self) -> str:
        return self.get_text(self.HEADING)

    def fill(self, name: str, description: str = None, sort_order: str = None):
        self.input_text(self.NAME_INPUT, name)
        if description is not None:
            self.input_text(self.DESCRIPTION_TEXTAREA, description)
        if sort_order is not None:
            self.input_text(self.SORT_INPUT, sort_order)
        return self

    def save(self) -> str:
        form = self.find_element(self.FORM)
        self.click(self.SAVE_BTN)
        alert_text = self.get_alert_text_and_accept()
        if alert_text == "保存成功":
            WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(EC.staleness_of(form))
        return alert_text
