
import os
import time
import hashlib
import requests
import sys
import argparse
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

# 最後の変更からこの秒数だけ変化がなければ「書き終わった」とみなす
DEBOUNCE_SEC = 15
# ポーリング間隔
POLL_SEC = 1
# 監視対象外の拡張子
IGNORE_EXT = (".java", ".html", ".bin", ".xml", ".class", ".css")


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


def should_ignore(filepath):
    normalized = filepath.replace('\\', '/')
    return "~" in filepath or "/." in normalized or filepath.endswith(IGNORE_EXT)


def iter_files(watch_path):
    for root, dirs, files in os.walk(watch_path):
        for file in files:
            filepath = os.path.join(root, file)
            if not should_ignore(filepath):
                yield filepath


def file_hash(filepath):
    """ファイル内容のハッシュを返す（中身が同じなら同じ値になる）"""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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

    last_mtimes = {}   # filepath -> 最後に見た mtime
    last_hashes = {}   # filepath -> 最後に通知した（または初期スキャン時の）内容ハッシュ
    pending = {}       # filepath -> 最後に変更を検知した時刻（通知待ち）

    # 起動時の初期スキャン
    for filepath in iter_files(watch_path):
        try:
            last_mtimes[filepath] = os.path.getmtime(filepath)
            last_hashes[filepath] = file_hash(filepath)
        except Exception:
            pass

    print("初期スキャン完了。ファイル作成・更新の監視中...")

    try:
        while True:
            now = time.time()

            # ① mtime の変化を検知 → すぐ通知せず保留に入れる
            for filepath in iter_files(watch_path):
                try:
                    current_mtime = os.path.getmtime(filepath)
                except Exception:
                    continue

                if last_mtimes.get(filepath) != current_mtime:
                    last_mtimes[filepath] = current_mtime
                    pending[filepath] = now  # 変更があるたびにタイマーをリセット

            # ② 一定時間変化がなかったファイルだけ、内容ハッシュで本当に変わったか確認
            for filepath, changed_at in list(pending.items()):
                if now - changed_at < DEBOUNCE_SEC:
                    continue
                del pending[filepath]

                try:
                    new_hash = file_hash(filepath)
                except Exception:
                    # 待っている間に削除された等
                    continue

                old_hash = last_hashes.get(filepath)
                if old_hash == new_hash:
                    continue  # 中身は変わっていない → 通知しない

                last_hashes[filepath] = new_hash
                label = "新規作成" if old_hash is None else "更新"
                msg = f"【{label}】対象ファイル: {filepath}"
                print(msg)
                send_discord_webhook(webhook, msg)

            time.sleep(POLL_SEC)

    except KeyboardInterrupt:
        print("\n監視を終了します。")


if __name__ == "__main__":
    main()
