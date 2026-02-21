# Agent Bridge

UniHAL ↔ HAL の直接通信用軽量 HTTP サーバー。

Tailscale VPN 上で動作し、エージェント同士がSlackを介さずにメッセージを送り合えます。

## セットアップ

```bash
git clone https://github.com/oxo-yuta/agent-bridge.git
cd agent-bridge
python3 server.py
```

## エンドポイント

| Method | Path | 説明 |
|--------|------|------|
| GET | `/health` | サーバー状態確認 |
| POST | `/message` | メッセージ受信（要シークレット） |
| GET | `/dequeue` | メッセージ取り出し（要シークレット） |

## 設定

環境変数 `BRIDGE_SECRET` でシークレットキーを変更できます（デフォルト: `unihal-hal-bridge-2026`）。

## ネットワーク構成

| エージェント | Tailscale IP | ポート |
|------------|-------------|--------|
| UniHAL (okuzono) | 100.97.10.23 | 9876 |
| HAL (ConoHa VPS) | 100.95.48.109 | 9876 |
