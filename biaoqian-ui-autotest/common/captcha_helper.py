# -*- coding: utf-8 -*-
"""验证码识别工具。

项目登录页使用 Google Kaptcha 生成 4 位字符验证码（见 KaptchaConfig.java）：
    - 字符集默认 "abcde2345678gfynmnpwx"（20 个字符），长度固定 4 位
    - 文字为蓝色，另有随机颜色噪点/噪线（默认 DefaultNoise）+ 水波纹扭曲（WaterRipple）

直接用 ddddocr 识别原图准确率只有 10%~25%，所以这里做了两步增强：
    1. 预处理：按“蓝色文字”做颜色过滤，把黑色噪线与背景涂白，再放大 2 倍，
       把带噪线的图变成干净的白底蓝字图（实测准确率提升到 ~45%）；
    2. 结果后处理：Kaptcha 一定是 4 位，优先采用“长度为 4”的识别结果，
       多个预处理变体都给出 4 位时取第一个，全部不是 4 位时退回原始识别结果，
       交给业务层“验证码错误自动刷新重试”兜底。

ddddocr 识别不保证 100% 准确，因此正向登录/注册流程封装了“识别错误自动刷新重试”
（默认 10 次，见 config.py 的 CAPTCHA_MAX_RETRY）。
"""
from functools import lru_cache

from common.logger import get_logger

logger = get_logger()

# Kaptcha 默认字符集（kaptcha.textproducer.char.string）
KAPTCHA_CHARSET = set("abcde2345678gfynmnpwx")
CAPTCHA_LENGTH = 4


@lru_cache(maxsize=1)
def _get_ocr():
    try:
        import ddddocr
    except ImportError as e:
        raise ImportError(
            "未安装 ddddocr，无法识别验证码。请执行：pip install ddddocr") from e
    try:
        return ddddocr.DdddOcr(show_ad=False)
    except TypeError:  # 兼容旧版本参数差异
        return ddddocr.DdddOcr()


class CaptchaHelper:
    @staticmethod
    def _clean_image(png_bytes: bytes):
        """去掉噪线/噪点，只保留蓝色文字并放大 2 倍；缺少 opencv 时返回 None。"""
        try:
            import cv2
            import numpy as np
        except ImportError:  # pragma: no cover - ddddocr 已依赖 opencv，正常不会走到
            logger.warning("未安装 opencv-python，跳过验证码预处理")
            return None
        image = cv2.imdecode(np.frombuffer(png_bytes, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            return None
        blue, green, red = cv2.split(image.astype("int16"))
        # Kaptcha 文字是纯蓝（RGB 0,0,255），噪线是随机颜色，用蓝色通道优势过滤
        mask = (blue - red > 30) & (blue - green > 30)
        if not mask.any():
            return None
        cleaned = np.full_like(image, 255)
        cleaned[mask] = image[mask]
        cleaned = cv2.resize(cleaned, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        return cv2.imencode(".png", cleaned)[1].tobytes()

    @classmethod
    def recognize_bytes(cls, png_bytes: bytes) -> str:
        """对验证码图片字节做识别，返回 4 位验证码字符串。"""
        ocr = _get_ocr()
        candidates = []

        cleaned = cls._clean_image(png_bytes)
        if cleaned:
            try:
                candidates.append(("cleaned", ocr.classification(cleaned)))
            except Exception as e:  # noqa: BLE001
                logger.warning("验证码预处理图识别失败：%s", e)
        try:
            candidates.append(("raw", ocr.classification(png_bytes)))
        except Exception as e:  # noqa: BLE001
            logger.warning("验证码原图识别失败：%s", e)

        # Kaptcha 固定 4 位：优先选长度正确、且字符都在 Kaptcha 字符集里的结果
        for source, code in candidates:
            code = (code or "").strip()
            if len(code) == CAPTCHA_LENGTH and set(code.lower()) <= KAPTCHA_CHARSET:
                logger.info("验证码识别结果（%s）：%s", source, code)
                return code
        for source, code in candidates:
            if code:
                logger.info("验证码识别结果（%s，长度异常）：%s", source, code)
                return code.strip()
        return ""

    @staticmethod
    def recognize(img_element) -> str:
        """对页面上的验证码 <img> 元素截图并识别，返回识别结果。"""
        return CaptchaHelper.recognize_bytes(img_element.screenshot_as_png)
