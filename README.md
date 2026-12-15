# pockyt-restock

每小时查一次 [Pockyt Shop 美区 Apple 礼品卡](https://shop.pockyt.io/brands/all#/pages/detail/index?brand=Apple%20Gift%20Card)，有面额从"补货中"变为有货时用 WxPusher 推送。

1. 扫 [WxPusher 文档](https://wxpusher.zjiecode.com/docs/#/?id=spt)里的二维码，拿到 `SPT_` 开头的 token。
2. 存成仓库 secret：`gh secret set WXPUSHER_SPT`（不要写进代码）。
3. 手动运行一次 `check` workflow，会收到一条测试推送。

想在微信里收到：WxPusher App → 我的 → 推送渠道 → 绑定微信 ClawBot。每次激活只管 24 小时、最多 10 条，过期后要在微信里给 ClawBot 回任意内容重新激活。App 通知不受此限制。

本地自检：`python test_check.py`
