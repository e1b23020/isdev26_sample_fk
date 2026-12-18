
import os
import time
import requests
import sys
import argparse
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

def send_discord_webhook(webhook_url, message):
    try:
        response = requests.post(
            webhook_url,
            json={"content": message},
            timeout=10
        )
        response.raise_for_status()
        print(f"Discord通知送信成功: {message}")
    except Exception as e:
        print(f"Failed to send webhook: {e}", file=sys.stderr)

def main():
    watch_path = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser()
    parser.add_argument("--webhook", "-w", default=None, help="Discord webhook URL")
    args = parser.parse_args()

    # コマンドライン引数を優先し、なければ.envから取得
    webhook = args.webhook or os.environ.get("DISCORD_WEBHOOK_URL")

    if not webhook:
        print("DISCORD_WEBHOOK_URL が設定されていません。")
        sys.exit(1)

    print(f"監視を開始します（ポーリング方式）: {watch_path}")

    last_mtimes = {}

    # 起動時の初期スキャン
    for root, dirs, files in os.walk(watch_path):
        for file in files:
            filepath = os.path.join(root, file)
            ignore_exp = (".java", ".html", "bin", "xml", "class", "css")

            if filepath.count("~") or "/." in filepath.replace('\\', '/') or filepath.endswith(ignore_exp):
                continue

            try:
                last_mtimes[filepath] = os.path.getmtime(filepath)
            except Exception:
                pass

    print("初期スキャン完了。ファイル作成・更新の監視中...")

    try:
        while True:
            for root, dirs, files in os.walk(watch_path):
                for file in files:
                    filepath = os.path.join(root, file)
                    ignore_exp = (".java", ".html", "bin", "xml", "class", "css")

                    if filepath.count("~") or "/." in filepath.replace('\\', '/') or filepath.endswith(ignore_exp):
                        continue

                    try:
                        current_mtime = os.path.getmtime(filepath)

                        if filepath not in last_mtimes:
                            last_mtimes[filepath] = current_mtime
                            msg = f"【新規作成】対象ファイル: {filepath}"
                            print(msg)
                            send_discord_webhook(webhook, msg)
                            continue

                        if current_mtime > last_mtimes[filepath]:
                            last_mtimes[filepath] = current_mtime
                            msg = f"【更新】対象ファイル: {filepath}"
                            print(msg)
                            send_discord_webhook(webhook, msg)

                    except Exception:
                        pass

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n監視を終了します。")

if __name__ == "__main__":
    main()
