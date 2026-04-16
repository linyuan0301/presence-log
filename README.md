# presence-log

一个轻量的命令行在场感知工具。每次 check-in 问三个问题，计算「在场指数」，帮你注意到自己究竟在不在当下。

## 安装

```bash
pip install rich
```

## 使用

```bash
# check-in（默认命令）
python presence.py
python presence.py check

# 查看今天的 timeline
python presence.py today

# 查看最近7天历史
python presence.py history
```

## 在场指数计算

- 脑子跟上？ → 完全在线 100 / 一半一半 60 / 飘走了 30 / 空白 10
- 身体感觉 → 紧绷/麻木/疲惫 各扣10分；放松/清醒/暖 各加10分
- 最终 clamp 到 0–100

≥70 绿色 · 40–69 黄色 · <40 红色

## 数据

记录存在 `data/YYYY-MM-DD.json`，纯 JSON，随时可查。
