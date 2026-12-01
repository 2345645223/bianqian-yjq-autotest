# -*- coding: utf-8 -*-
"""标签管理（templates/admin/tag/list.html、templates/admin/tag/form.html）

列表页：标签名称、颜色、预览、被引用信息数量，支持编辑 / 删除。
表单页：名称 + 颜色（新增时默认 #3498db）；保存后 alert('保存成功') 跳回列表。
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import BASE_URL, DEFAULT_TIMEOUT
from pages.admin_base_page import AdminBasePage


class AdminTagListPage(AdminBasePage):
    URL = BASE_URL + "/admin/tag/list"
    EXPECTED_TITLE = "标签管理"

    ADD_LINK = (By.CSS_SELECTOR, ".toolbar a.btn-success")

    # 表格列下标
    COL_ID, COL_NAME, COL_COLOR, COL_PREVIEW, COL_COUNT, COL_TIME, COL_OP = range(7)

    def load(self):
        self.open(self.URL)
        self.wait_table_present()
        return self

    def names(self) -> list:
        return self.column_values(self.COL_NAME)

    def colors(self) -> list:
        return self.column_values(self.COL_COLOR)

    def open_add(self):
        self.click(self.ADD_LINK)
        self.find_element(AdminTagFormPage.FORM)
        return AdminTagFormPage(self.driver)

    def edit_by_name(self, name: str):
        self.click_row_button(name, "编辑")
        self.find_element(AdminTagFormPage.FORM)
        return AdminTagFormPage(self.driver)

    def delete_by_name(self, name: str):
        return self.confirm_delete(name)

    def cancel_delete_by_name(self, name: str) -> str:
        return self.cancel_delete(name)


class AdminTagFormPage(AdminBasePage):
    """新增 / 编辑标签表单页。"""

    FORM = (By.CSS_SELECTOR, "#tagForm")
    HEADING = (By.CSS_SELECTOR, ".form-box h2")
    NAME_INPUT = (By.NAME, "name")
    COLOR_INPUT = (By.NAME, "color")
    SAVE_BTN = (By.CSS_SELECTOR, "#tagForm button[type='submit']")
    RETURN_LINK = (By.CSS_SELECTOR, "#tagForm a.btn-secondary")

    def heading(self) -> str:
        return self.get_text(self.HEADING)

    def fill_name(self, name: str):
        self.input_text(self.NAME_INPUT, name)
        return self

    def set_color(self, color: str):
        """<input type="color"> 用原生 send_keys 会校验格式，这里直接写 value 后触发 input 事件。"""
        el = self.find_element(self.COLOR_INPUT)
        self.execute_script(
            "arguments[0].value = arguments[1];"
            "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));",
            el, color)
        return self

    def save(self) -> str:
        form = self.find_element(self.FORM)
        self.click(self.SAVE_BTN)
        alert_text = self.get_alert_text_and_accept()
        if alert_text == "保存成功":
            WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(EC.staleness_of(form))
        return alert_text
