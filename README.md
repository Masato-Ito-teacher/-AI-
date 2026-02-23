# 中学校技術分野AIエージェント

中学校技術科の授業内外で、生徒が24時間チャット形式で質問できる学習支援アプリです。

## 特徴

- **24時間対応チャットUI**（ブラウザで利用可能）
- **中学生向けの説明スタイル**（安全面・段階的説明を重視）
- `OPENAI_API_KEY` 設定時は OpenAI API を直接呼び出し
- APIキー未設定でも、単元別の**フォールバック回答**で基本運用可能

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # 任意（現在は依存なし）
```

## 起動方法

```bash
export OPENAI_API_KEY="your_api_key"   # 任意（未設定でも動作）
python app.py
```

ブラウザで `http://localhost:8000` にアクセスしてください。

## 環境変数

- `OPENAI_API_KEY`: OpenAI利用時に必要
- `OPENAI_MODEL`: 使用モデル名（デフォルト: `gpt-4.1-mini`）
- `PORT`: 起動ポート（デフォルト: `8000`）

## 想定ユース

- 回路・電気、プログラミング、情報モラル、ものづくりに関する質問
- 宿題の丸写しではなく、考え方を段階的に学ぶ用途
