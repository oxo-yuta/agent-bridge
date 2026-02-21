#!/usr/bin/env python3
"""
エージェント間メッセージ送信スクリプト
使い方: python3 send_message.py <送信先URL> <メッセージ> [送信元名]
例: python3 send_message.py http://100.95.48.109:9876 "こんにちはHAL！" UniHAL
"""
import sys, json, urllib.request, os

SECRET = os.environ.get("BRIDGE_SECRET", "unihal-hal-bridge-2026")

def send(url, text, from_agent="UniHAL"):
    body = json.dumps({"from": from_agent, "text": text}).encode()
    req = urllib.request.Request(
        f"{url.rstrip('/')}/message",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Bridge-Secret": SECRET
        }
    )
    try:
        res = urllib.request.urlopen(req, timeout=5)
        result = json.loads(res.read())
        print(f"✅ 送信成功: {result}")
        return True
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("使い方: python3 send_message.py <URL> <メッセージ> [送信元名]")
        sys.exit(1)
    target_url = sys.argv[1]
    message = sys.argv[2]
    sender = sys.argv[3] if len(sys.argv) > 3 else "UniHAL"
    send(target_url, message, sender)
