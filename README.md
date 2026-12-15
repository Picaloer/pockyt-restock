# pockyt-restock

每小时 0 分查一次 [Pockyt Shop 美区 Apple 礼品卡](https://shop.pockyt.io/brands/all#/pages/detail/index?brand=Apple%20Gift%20Card)，有面额从"补货中"变为有货时用 WxPusher 推送。

跑在 Linux 服务器的 systemd 定时器上，只需要 Python 3。没有用 GitHub Actions 定时，因为它在这个仓库里一直没按时触发。

## 部署

`pockyt-restock.service` 里的 `User=pica` 换成你自己的用户名，下面 `install -d` 的用户也一样。

```sh
sudo install -d -o pica /opt/pockyt-restock
sudo install -m 644 check.py /opt/pockyt-restock/
sudo install -m 644 pockyt-restock.service pockyt-restock.timer /etc/systemd/system/
echo 'WXPUSHER_SPT=' | sudo install -m 600 /dev/stdin /etc/pockyt-restock.env
sudo systemctl daemon-reload
sudo systemctl enable --now pockyt-restock.timer
```

扫 [WxPusher 文档](https://wxpusher.zjiecode.com/docs/#/?id=spt)里的二维码拿到 `SPT_` 开头的 token，填进 `/etc/pockyt-restock.env`，不要写进代码。

## 常用命令

```sh
systemctl list-timers pockyt-restock.timer     # 下次检查时间
sudo journalctl -u pockyt-restock -n 20        # 检查记录和报错
WXPUSHER_SPT=SPT_xxx python3 check.py --test   # 发一条测试推送
python3 test_check.py                          # 自检，不联网
```

想在微信里收到：WxPusher App → 我的 → 推送渠道 → 绑定微信 ClawBot。每次激活只管 24 小时、最多 10 条，过期后要在微信里给 ClawBot 回任意内容重新激活。App 通知不受此限制。
