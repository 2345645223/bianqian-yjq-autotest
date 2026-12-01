# -*- coding: utf-8 -*-
"""一键执行入口：python run.py
可通过命令行参数透传给 pytest，例如：
    python run.py -m smoke            # 只跑冒烟用例
    python run.py tests/test_home.py  # 只跑某个文件
"""
import sys

import pytest

if __name__ == "__main__":
    args = sys.argv[1:] or ["tests"]
    sys.exit(pytest.main(args))
