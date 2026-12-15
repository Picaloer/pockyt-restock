"""自检: python test_check.py（不联网，不发真实推送）"""
import os
import sys
import tempfile

import check


def resp(*items):
    return {"ret_code": "SUCCEEDED", "result": [
        {"region": "US", "mini_amount": lo, "max_amount": hi, "sub_status": s} for lo, hi, s in items]}


OUT = resp(("2", "500", "out_of_stock,unionpay_disabled"), ("10", "10", "restocking"))
IN = resp(("2", "500", "unionpay_disabled"), ("10", "10", None), ("20", "20", "out_of_stock"))

assert check.in_stock(OUT) == []
assert check.in_stock(IN) == ["USD 2-500", "USD 10"]
for bad in ({"ret_code": "SUCCEEDED", "result": []}, {"ret_code": "FAILED"}):
    try:
        check.in_stock(bad)
    except RuntimeError:
        continue
    raise AssertionError(f"应报错: {bad}")

sys.argv = ["check.py"]
os.environ["WXPUSHER_SPT"] = "SPT_fake"
sent = []
code = 1000


def fake_request(url, body=None):
    if body is None:
        return shop
    sent.append(body)
    return {"code": code, "msg": ""}


check.request = fake_request
with tempfile.TemporaryDirectory() as d:
    check.STATE = os.path.join(d, "state.json")

    def run(r):
        global shop
        shop = r
        check.main()
        return len(sent)

    assert run(OUT) == 0  # 缺货不推
    code = 1001
    try:
        run(IN)
        raise AssertionError("推送失败应报错")
    except RuntimeError:
        pass
    code = 1000
    assert run(IN) == 2  # 上次推送失败，重试
    assert run(IN) == 2  # 持续有货不重复推
    assert run(OUT) == 2  # 又卖完
    assert run(IN) == 3  # 再次补货再推

print("ok")
