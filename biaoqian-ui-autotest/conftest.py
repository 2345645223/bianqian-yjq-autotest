# -*- coding: utf-8 -*-
"""pytest 全局配置：
1. 将项目根目录加入 sys.path，保证 config/common/pages 可导入；
2. 提供 driver 夹具（每个用例独立浏览器，用后自动退出）；
3. 用例失败时自动截图并附加到 HTML 报告。
"""
import os
import sys

import pytest

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from common.browser import create_driver  # noqa: E402
from common.logger import get_logger  # noqa: E402
from config.config import ADMIN_PASSWORD, ADMIN_USERNAME, SCREENSHOT_DIR  # noqa: E402


logger = get_logger()


@pytest.fixture()
def driver():
    """每个用例启动一个全新浏览器，结束后退出。"""
    drv = create_driver()
    yield drv
    try:
        drv.quit()
    except Exception as e:  # noqa: BLE001
        logger.warning("浏览器退出异常：%s", e)


@pytest.fixture()
def admin_home(driver):
    """前置条件：使用 admin/admin123 登录管理后台，返回后台首页页面对象。

    管理后台的绝大多数用例都需要“已登录”状态，统一放在夹具里，
    避免每个用例重复写登录 + 验证码识别代码。
    """
    from pages.admin_home_page import AdminHomePage
    from pages.admin_login_page import AdminLoginPage

    login_page = AdminLoginPage(driver).load()
    alert_text = login_page.login_with_captcha(ADMIN_USERNAME, ADMIN_PASSWORD)
    assert alert_text == "登录成功", f"管理员登录失败：{alert_text}"

    home = AdminHomePage(driver)
    home.wait_url_contains("/admin/index")
    return home


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例失败时自动截图。"""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            shot_path = os.path.join(SCREENSHOT_DIR, f"{item.name}_fail.png")
            try:
                drv.save_screenshot(shot_path)
                logger.info("用例失败截图：%s", shot_path)
                # 附加到 pytest-html 报告
                extra = getattr(report, "extras", [])
                from pytest_html import extras
                extra.append(extras.image(shot_path))
                report.extras = extra
            except Exception as e:  # noqa: BLE001
                logger.warning("失败截图异常：%s", e)
