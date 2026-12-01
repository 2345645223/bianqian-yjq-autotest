# -*- coding: utf-8 -*-
"""信息管理（templates/admin/info/list.html、templates/admin/info/form.html）

列表页：按分类 + 标题关键字检索、分页、编辑 / 删除。
表单页：标题、分类、标签（复选框）、封面、内容、状态；保存后 alert('保存成功') 跳回列表。
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.config import BASE_URL, DEFAULT_TIMEOUT
from pages.admin_base_page import AdminBasePage


class AdminInfoListPage(AdminBasePage):
    URL = BASE_URL + "/admin/info/list"
    EXPECTED_TITLE = "信息管理"

    CATEGORY_SELECT = (By.CSS_SELECTOR, ".toolbar form select[name='categoryId']")
    KEYWORD_INPUT = (By.CSS_SELECTOR, ".toolbar form input[name='keyword']")
    SEARCH_BTN = (By.CSS_SELECTOR, ".toolbar form button[type='submit']")
    ADD_LINK = (By.CSS_SELECTOR, ".toolbar a.btn-success")
    PAGINATION = (By.CSS_SELECTOR, ".pagination")

    # 表格列下标
    COL_ID, COL_TITLE, COL_CATEGORY, COL_TAGS, COL_VIEW, COL_STATUS, COL_TIME, COL_OP = range(8)

    def load(self):
        self.open(self.URL)
        self.wait_table_present()
        return self

    def search(self, keyword=None, category=None):
        """按标题关键字 / 分类检索，等待服务端渲染出新的结果列表。"""
        old_table = self.find_element(self.TABLE)
        if keyword is not None:
            self.input_text(self.KEYWORD_INPUT, keyword)
        if category is not None:
            self.select_by_visible_text(self.CATEGORY_SELECT, category)
        self.click(self.SEARCH_BTN)
        # 表单是 GET 提交，整页刷新：等旧表格失效、新表格渲染完成
        WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(EC.staleness_of(old_table))
        self.wait_table_present()
        if keyword is not None:
            self.wait_value(self.KEYWORD_INPUT, keyword)
        if category is not None:
            WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(
                lambda d: Select(d.find_element(*self.CATEGORY_SELECT))
                .first_selected_option.text.strip() == category)
        return self

    def titles(self) -> list:
        return self.column_values(self.COL_TITLE)

    def categories(self) -> list:
        return self.column_values(self.COL_CATEGORY)

    def open_add(self):
        self.click(self.ADD_LINK)
        self.find_element((By.CSS_SELECTOR, "#infoForm"))
        return AdminInfoFormPage(self.driver)

    def edit_by_title(self, title: str):
        self.click_row_button(title, "编辑")
        self.find_element((By.CSS_SELECTOR, "#infoForm"))
        return AdminInfoFormPage(self.driver)

    def delete_by_title(self, title: str):
        return self.confirm_delete(title)

    def cancel_delete_by_title(self, title: str) -> str:
        return self.cancel_delete(title)


class AdminInfoFormPage(AdminBasePage):
    """新增 / 编辑信息表单页。"""

    FORM = (By.CSS_SELECTOR, "#infoForm")
    HEADING = (By.CSS_SELECTOR, ".form-box h2")
    TITLE_INPUT = (By.NAME, "title")
    CATEGORY_SELECT = (By.NAME, "categoryId")
    TAG_CHECKBOXES = (By.CSS_SELECTOR, ".checkbox-group input[name='tagIds']")
    CONTENT_TEXTAREA = (By.NAME, "content")
    STATUS_SELECT = (By.NAME, "status")
    SAVE_BTN = (By.CSS_SELECTOR, "#infoForm button[type='submit']")
    RETURN_LINK = (By.CSS_SELECTOR, "#infoForm a.btn-secondary")

    def heading(self) -> str:
        return self.get_text(self.HEADING)

    def tag_checkbox(self, tag_name: str) -> tuple:
        return (By.XPATH,
                f"//div[contains(@class,'checkbox-group')]"
                f"//label[normalize-space(.)='{tag_name}']/input")

    def check_tags(self, tag_names: list):
        for name in tag_names:
            checkbox = self.find_element(self.tag_checkbox(name))
            if not checkbox.is_selected():
                checkbox.click()

    def fill(self, title: str, category: str = None, content: str = None,
             tag_names: list = None, status: str = None):
        self.input_text(self.TITLE_INPUT, title)
        if category is not None:
            self.select_by_visible_text(self.CATEGORY_SELECT, category)
        if content is not None:
            self.input_text(self.CONTENT_TEXTAREA, content)
        if tag_names:
            self.check_tags(tag_names)
        if status is not None:
            self.select_by_visible_text(self.STATUS_SELECT, status)
        return self

    def save(self) -> str:
        """点击保存并返回弹窗文本；保存成功时等待跳回列表页。"""
        form = self.find_element(self.FORM)
        self.click(self.SAVE_BTN)
        alert_text = self.get_alert_text_and_accept()
        if alert_text == "保存成功":
            WebDriverWait(self.driver, DEFAULT_TIMEOUT).until(EC.staleness_of(form))
        return alert_text
