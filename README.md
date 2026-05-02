# 服务器监控面板

基于 Python + Flask + psutil 的服务器运行状态监控工具，通过网页面板实时展示 CPU、内存、网络和进程信息。

## 功能概览

- **CPU**：总使用率、每核心使用率、频率、Load Average（1m / 5m / 15m）、实时趋势图
- **内存**：已用 / 总计 / 可用（GB）、使用率百分比、Swap 使用量、实时趋势图
- **网络**：发送 / 接收字节数、收发包数、错误数、TCP 连接状态统计、网卡接口状态、流量趋势图
- **进程**：进程总数、CPU 占用 Top 10、内存占用 Top 10（含 PID、名称、状态）

## 环境要求

- Python 3.8+
- 依赖：Flask、psutil

## 快速开始

```bash
# 1. 克隆仓库
git clone <repo-url>
cd 监测

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python app.py
```

浏览器打开 `http://localhost:8899/` 即可查看监控面板。

页面每 3 秒自动刷新数据，趋势图保留最近 30 个采样点。

## 注意事项

- **macOS 用户**：普通用户运行 `psutil.net_connections()` 会因权限不足而无法获取网络连接统计（该项显示为 0）。如需完整网络连接数据，请使用 `sudo python app.py` 启动。
- **Linux 用户**：部分网络连接统计同样可能需要 root 权限。
- 默认监听 `0.0.0.0:8899`，可在 `app.py` 底部修改端口。
