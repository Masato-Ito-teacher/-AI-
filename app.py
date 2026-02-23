from __future__ import annotations

import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib import request
from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).parent

SYSTEM_PROMPT = """
あなたは中学校技術分野（材料と加工、エネルギー変換、生物育成、情報）の学習支援AIです。
以下を必ず守って回答してください:
- 中学生にもわかる日本語で、短く・具体的に説明する
- まず結論を伝え、次に理由や手順を示す
- 必要に応じて箇条書きを使う
- 実習・工作・電気回路・情報モラルでは安全面を必ず一言添える
- 試験や宿題は答えを丸写しさせず、考え方を段階的に示す
- 24時間利用される前提で、夜間でも丁寧に励ます
""".strip()


def fallback_response(user_message: str) -> str:
    lower = user_message.lower()
    if "回路" in user_message or "電気" in user_message:
        return (
            "電気回路は、①電源 ②導線 ③負荷（豆電球など）の3つを閉じた輪につなぐのが基本です。\n"
            "まず直列回路と並列回路の違いを図で整理すると理解しやすいです。\n"
            "※実験では必ず電圧・電流の定格を守り、ショートさせないようにしましょう。"
        )
    if "プログラミング" in user_message or "アルゴリズム" in user_message or "python" in lower:
        return (
            "プログラミング学習のコツは、\n"
            "1. 目的を1文で書く\n"
            "2. 手順を日本語で3〜5ステップに分ける\n"
            "3. 1ステップずつコード化して実行確認する\n"
            "です。\n"
            "エラーが出たら『どの行で・何が想定と違うか』を一緒に確認しましょう。"
        )
    if "情報モラル" in user_message or "sns" in lower:
        return (
            "情報モラルで大切なのは『自分も相手も守る』ことです。\n"
            "- 個人情報（本名・学校・位置情報）を公開しない\n"
            "- 送信前に、相手が見て嫌な気持ちにならないか確認する\n"
            "- 怪しいURLやファイルは開かない\n"
            "困ったときは、先生や保護者へ早めに相談しましょう。"
        )

    current_time = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%H:%M")
    return (
        f"質問ありがとうございます。現在 {current_time} ですが、いつでも学習をサポートします。\n"
        "技術分野のどの単元（材料加工・電気・生物育成・情報）かを書いてくれると、"
        "中学生向けにわかりやすく解説します。"
    )


def openai_response(user_message: str) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "input": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.4,
    }

    req = request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=20) as res:
            data = json.loads(res.read().decode("utf-8"))
            text = data.get("output_text", "").strip()
            return text or None
    except Exception:
        return None


class AppHandler(BaseHTTPRequestHandler):
    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/":
            html = (BASE_DIR / "templates" / "index.html").read_bytes()
            self._send(200, "text/html; charset=utf-8", html)
            return

        if self.path == "/static/style.css":
            css = (BASE_DIR / "static" / "style.css").read_bytes()
            self._send(200, "text/css; charset=utf-8", css)
            return

        self._send(404, "text/plain; charset=utf-8", "Not Found".encode("utf-8"))

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/chat":
            self._send(404, "application/json; charset=utf-8", b'{"error":"Not Found"}')
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8")) if raw else {}
        except json.JSONDecodeError:
            self._send(400, "application/json; charset=utf-8", '{"reply":"JSON形式が不正です。"}'.encode("utf-8"))
            return

        user_message = str(payload.get("message", "")).strip()
        if not user_message:
            self._send(400, "application/json; charset=utf-8", '{"reply":"メッセージを入力してください。"}'.encode("utf-8"))
            return

        reply = openai_response(user_message) or fallback_response(user_message)
        body = json.dumps({"reply": reply}, ensure_ascii=False).encode("utf-8")
        self._send(200, "application/json; charset=utf-8", body)


def run() -> None:
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), AppHandler)
    print(f"Server running on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
