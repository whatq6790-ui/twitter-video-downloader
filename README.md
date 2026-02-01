# Twitter動画ダウンローダー

Twitter/Xの動画を簡単にダウンロードできるWebアプリケーション。

## 機能

- Twitter/XのポストURLから動画をダウンロード
- 複数の画質から選択可能（720p, 480p, 360p, 240p）
- モダンでレスポンシブなUI

## 技術スタック

- **バックエンド**: Python + Flask
- **動画取得**: yt-dlp
- **フロントエンド**: HTML/CSS/JavaScript

## ローカルでの実行

```bash
# 依存関係をインストール
pip install -r requirements.txt

# サーバーを起動
python app.py

# ブラウザで開く
# http://localhost:5000
```

## デプロイ

Render.comで無料ホスティング可能。render.yamlが含まれているので自動設定されます。

## 注意事項

- yt-dlpは定期的にアップデートが必要な場合があります
- 動画のダウンロードは個人利用の範囲でご使用ください

## ライセンス

MIT
