# -*- coding: utf-8 -*-
"""
ETL 公共工具：HTTP 抓取（curl.exe）、编码识别、省份标准化、路径管理。

设计说明
--------
* 部分 .gov.cn 站点对 Python/OpenSSL 的 TLS 握手返回 SSLEOF，实测 curl.exe（Windows 原生
  Schannel）可正常访问，因此统一以 subprocess 调 curl 抓取，避免依赖被网络栈差异卡住。
* 所有原始文件原样保存到 etl/raw/，不做任何修改，保证可追溯。
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

# ---------------------------------------------------------------- 路径
ETL_DIR = Path(__file__).resolve().parent
RAW_DIR = ETL_DIR / "raw"
OUT_DIR = ETL_DIR / "output"
RAW_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

CURL = "curl.exe"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

# ---------------------------------------------------------------- HTTP
def curl_get(url: str, referer: str | None = None, timeout: int = 60) -> bytes:
    """用 curl.exe 抓取 URL，返回原始字节。失败抛 RuntimeError。"""
    cmd = [CURL, "-sS", "-L", "--compressed", "-k",
           "--max-time", str(timeout), "-A", UA, url]
    if referer:
        cmd += ["-e", referer]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"curl 失败({proc.returncode}) {url}\n{proc.stderr.decode('utf-8', 'replace')[:300]}")
    if not proc.stdout:
        raise RuntimeError(f"curl 返回空内容 {url}")
    return proc.stdout


def download(url: str, rel_path: str, referer: str | None = None, force: bool = False) -> Path:
    """下载并保存到 etl/raw/<rel_path>；已存在则跳过（force=True 覆盖）。"""
    dst = RAW_DIR / rel_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.stat().st_size > 0 and not force:
        print(f"  [skip] {rel_path} ({dst.stat().st_size} B)")
        return dst
    data = curl_get(url, referer=referer)
    dst.write_bytes(data)
    print(f"  [ok]   {rel_path} ({len(data)} B)")
    return dst


def download_json(url: str, rel_path: str) -> dict:
    dst = RAW_DIR / rel_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not (dst.exists() and dst.stat().st_size > 0):
        dst.write_bytes(curl_get(url))
        print(f"  [ok]   {rel_path} ({dst.stat().st_size} B)")
    else:
        print(f"  [skip] {rel_path}")
    return json.loads(dst.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 编码
def decode_html(data: bytes) -> str:
    """按 <meta charset> 或常见中文编码解码，返回 str。"""
    head = data[:8192].decode("ascii", "ignore").lower()
    enc = None
    m = re.search(r'charset\s*=\s*["\']?\s*([\w-]+)', head)
    if m:
        enc = m.group(1)
    candidates = [enc, "utf-8", "gb18030"]
    for e in candidates:
        if not e:
            continue
        try:
            text = data.decode(e)
            if text.count("\ufffd") == 0:
                return text
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", "replace")


def strip_tags(html: str) -> str:
    """去掉标签并压缩空白，用于标题等纯文本提取。"""
    text = re.sub(r"<[^>]+>", "", html)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------- 省份
# 31 个省级行政区：adcode / 标准简称 / 全称
PROVINCES: list[tuple[int, str, str]] = [
    (110000, "北京", "北京市"), (120000, "天津", "天津市"), (130000, "河北", "河北省"),
    (140000, "山西", "山西省"), (150000, "内蒙古", "内蒙古自治区"), (210000, "辽宁", "辽宁省"),
    (220000, "吉林", "吉林省"), (230000, "黑龙江", "黑龙江省"), (310000, "上海", "上海市"),
    (320000, "江苏", "江苏省"), (330000, "浙江", "浙江省"), (340000, "安徽", "安徽省"),
    (350000, "福建", "福建省"), (360000, "江西", "江西省"), (370000, "山东", "山东省"),
    (410000, "河南", "河南省"), (420000, "湖北", "湖北省"), (430000, "湖南", "湖南省"),
    (440000, "广东", "广东省"), (450000, "广西", "广西壮族自治区"), (460000, "海南", "海南省"),
    (500000, "重庆", "重庆市"), (510000, "四川", "四川省"), (520000, "贵州", "贵州省"),
    (530000, "云南", "云南省"), (540000, "西藏", "西藏自治区"), (610000, "陕西", "陕西省"),
    (620000, "甘肃", "甘肃省"), (630000, "青海", "青海省"), (640000, "宁夏", "宁夏回族自治区"),
    (650000, "新疆", "新疆维吾尔自治区"),
]

# 全称 / 简称 / 常见变体 → adcode
_NAME2CODE: dict[str, int] = {}
for _code, _short, _full in PROVINCES:
    for _n in (_short, _full):
        _NAME2CODE[_n] = _code
_NAME2CODE.update({
    "内蒙古": 150000, "广西": 450000, "西藏": 540000, "宁夏": 640000, "新疆": 650000,
    "内蒙古自治区": 150000, "广西壮族自治区": 450000, "宁夏回族自治区": 640000,
    "新疆维吾尔自治区": 650000, "西藏自治区": 540000,
    "黑龙江省": 230000, "青海省": 630000,
})

CODE2SHORT = {c: s for c, s, _ in PROVINCES}
CODE2FULL = {c: f for c, _, f in PROVINCES}
SHORT2CODE = {s: c for c, s, _ in PROVINCES}


def normalize_province(name: str) -> tuple[str, int] | tuple[None, None]:
    """把任意写法（全称/简称/带空格）标准化为 (简称, adcode)。无法识别返回 (None, None)。"""
    if not name:
        return None, None
    key = re.sub(r"\s+", "", name).replace("省", "").replace("市", "") \
        if name not in _NAME2CODE else re.sub(r"\s+", "", name)
    key = re.sub(r"\s+", "", name)
    if key in _NAME2CODE:
        code = _NAME2CODE[key]
        return CODE2SHORT[code], code
    # 兜底：去掉后缀再试
    k2 = key.rstrip("省市自治区")
    if k2 in _NAME2CODE:
        code = _NAME2CODE[k2]
        return CODE2SHORT[code], code
    for variant, code in _NAME2CODE.items():
        if variant.startswith(key) or key.startswith(variant):
            return CODE2SHORT[code], code
    return None, None


# ---------------------------------------------------------------- 数字
def to_float(s: str) -> float | None:
    """把 '1,234.5' / '—' / '' 等解析为 float，失败返回 None。"""
    if s is None:
        return None
    t = str(s).strip().replace(",", "").replace("　", "")
    if t in ("", "-", "—", "…", "null", "None", "*"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def to_int(s: str) -> int | None:
    v = to_float(s)
    return None if v is None else int(round(v))