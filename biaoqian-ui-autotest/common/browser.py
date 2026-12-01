# -*- coding: utf-8 -*-
"""浏览器驱动工厂。

Selenium 4.6+ 自带 Selenium Manager，会自动下载并匹配浏览器驱动，
不需要再手动下载 msedgedriver / chromedriver 或写死驱动路径。

注意：如果你以前手动下载过驱动并放进了 PATH / Python 目录（本机就存在
C:\\Users\\Lenovo\\AppData\\Local\\Programs\\Python\\Python311\\msedgedriver.exe），
Selenium 会优先用 PATH 里的旧驱动，导致 “driver only supports version 150 /
Current browser version is 155” 的版本不匹配错误。
这里主动调用 Selenium Manager 解析出“与当前浏览器版本匹配”的驱动路径并显式使用，
绕开 PATH 里的旧驱动。
"""
from selenium import webdriver
from selenium.webdriver.common.selenium_manager import SeleniumManager

from common.logger import get_logger
from config.config import BROWSER, HEADLESS

logger = get_logger()


def _build_options():
    """构造浏览器启动参数。"""
    if BROWSER == "edge":
        options = webdriver.EdgeOptions()
    elif BROWSER == "chrome":
        options = webdriver.ChromeOptions()
    else:
        raise ValueError(f"不支持的浏览器：{BROWSER}，请在 config.py 中配置 edge 或 chrome")

    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--inprivate" if BROWSER == "edge" else "--incognito")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    return options


def _matched_driver_path():
    """通过 Selenium Manager 获取与浏览器版本匹配的驱动路径；失败则返回 None 走默认。

    注意：Selenium 4.51 的 SeleniumManager.binary_paths() 接收的是命令行参数列表
    （例如 ["--browser", "edge"]），不是 Options 对象；传错会抛
    TypeError: can only concatenate list (not "Options") to list。
    """
    try:
        result = SeleniumManager().binary_paths(["--browser", BROWSER])
        driver_path = result.get("driver_path")
        logger.info("Selenium Manager 匹配驱动：%s", driver_path)
        return driver_path
    except Exception as e:  # noqa: BLE001
        logger.warning("Selenium Manager 解析驱动失败，回退默认方式：%s", e)
        return None


def create_driver():
    """根据配置创建浏览器实例。"""
    logger.info("启动浏览器：%s（headless=%s）", BROWSER, HEADLESS)
    options = _build_options()
    driver_path = _matched_driver_path()

    if BROWSER == "edge":
        service = webdriver.EdgeService(executable_path=driver_path) if driver_path else webdriver.EdgeService()
        driver = webdriver.Edge(service=service, options=options)
    else:
        service = webdriver.ChromeService(executable_path=driver_path) if driver_path else webdriver.ChromeService()
        driver = webdriver.Chrome(service=service, options=options)

    driver.maximize_window()
    return driver
