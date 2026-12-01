# -*- coding: utf-8 -*-
"""全局配置：环境地址、浏览器、账号、超时等。
也可通过环境变量覆盖，例如：
    $env:BROWSER="chrome"; $env:HEADLESS="1"
"""
import os

# 被测系统基础地址（application.yml 中 server.port=8080, context-path=/）
BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")

# 浏览器：edge / chrome（Selenium 4 内置 Selenium Manager，会自动下载匹配驱动，无需手动配置）
BROWSER = os.getenv("BROWSER", "edge").lower()

# 是否无头模式（1=无头，后台运行不弹窗；0=有界面）
HEADLESS = os.getenv("HEADLESS", "0") == "1"

# 显式等待默认超时时间（秒）
DEFAULT_TIMEOUT = int(os.getenv("TIMEOUT", "10"))

# 失败自动截图目录
SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "reports", "screenshots")

# 日志目录
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "reports", "logs")

# 验证码识别失败时最大重试次数
# Kaptcha 带噪线+水波纹扭曲，ddddocr 单次识别率约 45%~60%，重试 10 次成功率 >99%
CAPTCHA_MAX_RETRY = int(os.getenv("CAPTCHA_MAX_RETRY", "10"))

# ---- 测试账号（来源：项目 schema.sql 初始化数据）----
USER_USERNAME = "user1"
USER_PASSWORD = "123456"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# ---- 管理后台页面预期值（来源：schema.sql 初始数据 + templates/admin/*.html）----
ADMIN_NICKNAME = "系统管理员"
ADMIN_BACKEND_TITLE = "管理后台"
ADMIN_HEADER_TITLE = "信息管理系统 - 管理后台"
ADMIN_MODULES = ["首页", "信息管理", "分类管理", "标签管理", "操作日志"]

# 初始化数据的最小数量（用于后台统计卡片的兜底断言，避免把种子数据写死）
ADMIN_SEED_MIN_INFO = 5
ADMIN_SEED_MIN_CATEGORY = 4
ADMIN_SEED_MIN_TAG = 8
ADMIN_SEED_MIN_USER = 2
