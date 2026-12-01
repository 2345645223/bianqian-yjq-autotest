# 标签信息管理系统（biaoqian）UI 自动化测试框架

基于 **Python + Selenium 4 + pytest + POM 页面对象模型** 搭建，对 biaoqian（Spring Boot + Thymeleaf）系统做 Web UI 自动化。

当前覆盖 **首页 / 用户登录 / 用户注册 / 管理员登录 / 管理后台（首页、信息、分类、标签、操作日志）/ 后台权限**，
共 47 条用例（46 passed + 1 xfail，xfail 用于跟踪一个已确认的权限缺陷）。

## 一、目录结构

```
biaoqian-ui-autotest/
├── config/
│   └── config.py              # 全局配置：地址、浏览器、超时、测试账号、后台预期值
├── common/                    # 公共能力层
│   ├── browser.py             # 浏览器工厂（Selenium Manager 自动管理驱动，无需手动下载）
│   ├── base_page.py           # POM 基类：显式等待、点击/输入、alert、表格、下拉框、截图
│   ├── captcha_helper.py      # ddddocr 识别图形验证码（去噪线预处理 + 4 位校验）
│   └── logger.py              # 日志（控制台 + 文件）
├── pages/                     # 页面对象层：每个页面一个类，封装元素定位与操作
│   ├── home_page.py
│   ├── user_login_page.py
│   ├── admin_login_page.py
│   ├── register_page.py
│   ├── admin_base_page.py     # 管理后台公共布局：顶部栏 / 左侧菜单 / 列表表格 / 删除确认
│   ├── admin_home_page.py     # 后台首页：统计卡片、菜单跳转
│   ├── admin_info_page.py     # 信息管理：列表（检索/分页）+ 新增/编辑表单
│   ├── admin_category_page.py # 分类管理：列表 + 新增/编辑表单
│   ├── admin_tag_page.py      # 标签管理：列表 + 新增/编辑表单
│   └── admin_log_page.py      # 操作日志
├── tests/                     # 测试用例层
│   ├── test_home.py
│   ├── test_user_login.py
│   ├── test_admin_login.py
│   ├── test_admin_home.py
│   ├── test_admin_info.py
│   ├── test_admin_category.py
│   ├── test_admin_tag.py
│   ├── test_admin_log.py
│   ├── test_admin_auth.py
│   └── test_register.py
├── reports/                   # 运行产物（自动生成）
│   ├── report.html            # HTML 测试报告
│   ├── screenshots/           # 失败自动截图
│   └── logs/                  # 运行日志
├── conftest.py                # pytest 夹具：driver 生命周期、admin_home 已登录夹具、失败截图钩子
├── pytest.ini                 # pytest 配置与用例标记
├── run.py                     # 一键运行入口
└── requirements.txt
```

## 二、环境准备（仅首次）

1. 启动被测系统：IDEA 中运行 `BiaoqianApplication`，确认控制台出现
   `Started BiaoqianApplication`，并能在浏览器**地址栏**访问 `http://localhost:8080`。
   同时确保本机 MySQL 已启动、`biaoqian_system` 库已按 `schema.sql` 初始化。
2. 安装依赖（框架自带独立虚拟环境 `.venv`，位于项目目录下）：

```powershell
# 进入框架目录
cd C:\Users\Lenovo\Doubao\chats\2026-10-19\new-chat\biaoqian-ui-autotest

# 激活虚拟环境
.\.venv\Scripts\Activate.ps1

# 安装依赖（若 .venv 已装好可跳过）
pip install -r requirements.txt
```

> Selenium 4 内置 Selenium Manager，首次运行会自动下载与本机 Edge/Chrome 匹配的驱动，
> 不需要手动下载 msedgedriver / chromedriver，也不用配置驱动路径。

## 三、执行测试

```powershell
# 激活虚拟环境后：
python run.py                        # 运行全部用例，生成 reports/report.html
python run.py -m smoke               # 只跑冒烟用例（首页、登录成功、退出）
python run.py -m admin               # 只跑管理员端全部用例
python run.py -m security            # 只跑权限/安全用例
python run.py tests/test_admin_tag.py  # 只跑某个测试文件
python run.py -k login               # 按名称筛选

# 也可以直接用 pytest：
pytest -m admin
```

切换浏览器 / 无头模式（默认 Edge 有界面）：

```powershell
$env:BROWSER="chrome"; $env:HEADLESS="1"; python run.py
```

运行结束后用浏览器打开 `reports/report.html` 查看报告；用例失败会自动截图到
`reports/screenshots/` 并嵌入报告。

用例标记说明（见 `pytest.ini`）：

| 标记 | 含义 |
|------|------|
| `smoke` | 冒烟用例，回归时先跑 |
| `user` | 用户端（首页登录/注册） |
| `admin` | 管理后台（管理员登录 + 各功能模块） |
| `register` | 用户注册 |
| `security` | 权限、越权、敏感字段等安全相关 |

## 四、测试账号（来自 schema.sql）

| 角色   | 用户名 | 密码     | 入口           |
|--------|--------|----------|----------------|
| 管理员 | admin  | admin123 | /admin/login   |
| 用户   | user1  | 123456   | /user/login    |
| 用户   | user2  | 123456   | /user/login    |

管理后台用例统一使用 `admin_home` 夹具（`conftest.py`）：自动用 `admin/admin123`
登录并返回后台首页对象，用例里不用重复写登录与验证码识别。

## 五、验证码说明

登录/注册都有 Kaptcha 4 位图形验证码（蓝色文字 + 随机噪线 + 水波纹扭曲）。
`common/captcha_helper.py` 做了三步处理提升稳定性：

1. **去噪线预处理**：按“蓝色文字”做颜色过滤，把噪线/背景涂白后放大 2 倍，
   单次识别率从约 10%~25% 提升到约 45%~60%；
2. **结果校验**：Kaptcha 固定 4 位且字符集固定（`abcde2345678gfynmnpwx`），
   优先采用长度为 4 的识别结果；
3. **失败自愈**：`login_with_captcha()` / `register_with_captcha()` 在提示“验证码错误”时
   重新加载页面换取新验证码并重试，默认 10 次（`CAPTCHA_MAX_RETRY`，可用环境变量覆盖）。
   按单次 50% 估算，连续 10 次全错的概率约 0.1%。

若 `ddddocr` 安装失败，可只跑不依赖验证码的页面类用例（首页、后台各列表/表单、权限校验）。

## 六、管理员端测试覆盖（本次新增）

| 测试文件 | 用例 | 覆盖点 |
|----------|------|--------|
| `test_admin_login.py` | 8 条 | 登录页元素、密码框掩码、验证码错误、密码错误、账号不存在、空表单必填拦截、验证码点击刷新、登录成功跳转后台 |
| `test_admin_home.py` | 6 条 | 欢迎区/系统标题/管理员昵称、左侧 5 个菜单、4 个统计卡片、统计数与分类/标签列表条数一致、逐菜单跳转 URL 与标题、退出登录回登录页 |
| `test_admin_info.py` | 7 条 | 列表表头与分页、标题关键字检索、无结果检索、按分类筛选、新增表单元素、编辑回显、**新增→检索→校验分类/标签/状态→删除** 闭环 |
| `test_admin_category.py` | 4 条 | 列表表头与初始化分类、新增表单默认排序、编辑回显、**新增→校验描述/排序→删除** 闭环 |
| `test_admin_tag.py` | 5 条 | 列表表头/颜色格式/初始化标签、新增默认颜色 `#3498db`、编辑回显、**新增→校验颜色与引用数→删除** 闭环、删除“取消”不改数据 |
| `test_admin_log.py` | 2 条 | 日志表头；标签增删后日志留痕（操作/模块/内容/IP/时间格式） |
| `test_admin_auth.py` | 3 条 | 未登录写接口被拒、普通用户越权写后台被拒、未登录访问后台页面（已知缺陷，xfail） |

设计要点：

- **数据自清理**：新增类用例都在 `finally` 中删除自己创建的数据，反复运行不会污染 `biaoqian_system` 库；
- **不依赖 ID**：列表操作按“行内文本”定位按钮（`//tr[.//td[normalize-space(.)='名称']]//button`），
  即使数据库 ID 变化也能稳定定位；
- **等待策略**：检索/保存/删除后统一等待“旧表格失效 + 新表格渲染”，避免 `StaleElementReferenceException` 和时序抖动。

## 七、权限测试与已知缺陷

后台 `WebConfig` 只注册了 `/uploads/**` 静态资源映射，**没有登录拦截器**，因此：

- 未登录直接访问 `http://localhost:8080/admin/index` 仍会正常渲染后台首页（页面级越权）；
- 但写接口（`/admin/tag/save`、`/admin/category/save`、`/admin/info/save` 等）在 Controller 内
  校验了 `session.admin`，未登录调用返回“请先登录”，这部分是安全的。

`test_admin_auth.py::test_admin_backend_requires_login` 按“应有行为”（应重定向到登录页）编写并标记
`xfail`：当前系统未修复，报告里显示为 **xfailed** 而不是失败；将来加上拦截器后会自动变成 **XPASS**，
可作为缺陷修复的回归信号。

## 八、如何新增一个用例（POM 三步）

1. 在 `pages/` 对应页面类里加元素定位器和操作方法（后台页面继承 `AdminBasePage`）；
2. 在 `tests/` 新建 `test_xxx.py`，通过 `driver`（或 `admin_home`）夹具拿到浏览器；
3. 用断言（assert）写预期，`python run.py` 运行。

示例：

```python
def test_demo(driver):
    page = HomePage(driver).load()   # 打开首页
    assert "信息管理系统" in page.get_title()


@pytest.mark.admin
def test_admin_tag_demo(admin_home):
    page = AdminTagListPage(admin_home.driver).load()   # 已登录状态打开标签管理
    assert "标签管理" in page.get_title()
```

## 九、常见问题排查

1. **`This version of Microsoft Edge WebDriver only supports ... version 150, Current browser version is 155`**
   说明 PATH 里有一个旧的手动驱动（本机位于
   `C:\Users\Lenovo\AppData\Local\Programs\Python\Python311\msedgedriver.exe`）。
   框架已通过 Selenium Manager 显式指定匹配驱动来绕开它；如果仍报错，
   直接删除/改名这个旧驱动即可，Selenium Manager 会自动下载正确版本。
   （注意：`SeleniumManager().binary_paths()` 在 Selenium 4.51 中接收的是参数列表
   `["--browser", "edge"]`，传 Options 对象会抛 TypeError，`common/browser.py` 已修正。）
2. **`ERR_CONNECTION_REFUSED` / 页面打不开**：先确认 Spring Boot 已启动完成
   （控制台出现 `Started BiaoqianApplication`）、MySQL 已启动且 `biaoqian_system` 库存在，
   并在浏览器**地址栏**输入 `http://localhost:8080`（不是搜索框）。
3. **端口不是 8080**：修改 `config/config.py` 里的 `BASE_URL`，或设置环境变量
   `$env:BASE_URL="http://localhost:端口号"`。
4. **验证码识别总失败**：ddddocr 对 Kaptcha 有一定成功率，框架已做去噪预处理并默认重试 10 次；
   仍不稳定可调大 `CAPTCHA_MAX_RETRY`（如 `$env:CAPTCHA_MAX_RETRY="20"`），
   或后端加测试开关固定验证码（需改动 Java 项目，当前框架未改动被测系统）。
5. **不想弹窗看浏览器**：`$env:HEADLESS="1"` 无头运行。

![image-20261020170450863](C:\Users\Lenovo\AppData\Roaming\Typora\typora-user-images\image-20261020170450863.png)
