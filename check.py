"""Pockyt Shop 美区 Apple 礼品卡补货时，用 WxPusher 推送。加 --test 只发一条测试消息。"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
API = "https://shop.pockyt.io/v1/gc/h/8ILXWsvC/products?brand=Apple%20Gift%20Card"
PAGE = "https://shop.pockyt.io/brands/all#/pages/detail/index?brand=Apple%20Gift%20Card"
WXPUSHER = "https://wxpusher.zjiecode.com/api/send/message/simple-push"


def request(url, body=None):
    data = json.dumps(body).encode() if body else None
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=20) as r:
        return json.load(r)


def in_stock(resp):
    """返回有货的面额。判断规则与网站前端的 detailIsSoldOut 一致。"""
    products = [p for p in resp.get("result") or [] if p["region"] == "US"]
    # 空列表说明接口变了，不能当成缺货，否则监控会悄悄失效
    if resp.get("ret_code") != "SUCCEEDED" or not products:
        raise RuntimeError(f"接口返回异常: {str(resp)[:300]}")
    faces = []
    for p in products:
        if {"out_of_stock", "restocking"} & set(re.split(r"[\s,|]+", p["sub_status"] or "")):
            continue
        low, high = p["mini_amount"], p["max_amount"]
        faces.append(f"USD {low}" if low == high else f"USD {low}-{high}")
    return faces


def push(summary, content):
    resp = request(WXPUSHER, {
        "content": content, "summary": summary, "contentType": 1,
        "url": PAGE, "spt": os.environ["WXPUSHER_SPT"],
    })
    if resp.get("code") != 1000:
        raise RuntimeError(f"WxPusher 推送失败: {resp.get('code')} {resp.get('msg')}")


def main():
    now = in_stock(request(API))
    print("有货:", now or "无")
    if "--test" in sys.argv:
        push("Pockyt 监控测试", f"推送正常。当前有货: {'、'.join(now) or '无'}\n{PAGE}")
        return
    old = []
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            old = json.load(f)["in_stock"]
    if set(now) - set(old):
        push("Apple 美区礼品卡补货了", f"有货面额: {'、'.join(now)}\n{PAGE}")
    # 推送成功后才写状态，失败时下次会重试。
    # month 让仓库每月至少有一次提交，避免 GitHub 因 60 天无活动停用定时任务。
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"month": f"{datetime.now(timezone.utc):%Y-%m}", "in_stock": now}, f)


if __name__ == "__main__":
    main()
