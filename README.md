# NOVA AI

NOVA AIは、iPhone買取市場の価格比較とスマートフォン相談を提供するデータ・AIサービスです。大量の価格情報を整理し、わかりやすい判断材料として届けます。

## 公開サイト

- NOVA AI: **https://ai.novatekku.com**
- AI回答テスト: **https://ai.novatekku.com/test**
- 会社サイト: **https://novatekku.com**
- GitHub: **https://github.com/jp-lzq/novatekku**

## 主な機能

- iPhone買取価格の店舗別比較
- 機種・容量・カラー別の査定
- 価格履歴とKラインチャート
- GPT-6 Lunaを使った価格分析とスマートフォン相談
- 日本語 / English / 中文 の3言語対応
- 店舗情報、公式サイト、買取導線の案内

## データ概要

| 項目 | データ量 |
|------|----------|
| 最新価格データ | 1,000万件以上 |
| 価格履歴データ | 5,000万件以上（2020年〜2025年） |

## 公開ページ

- NOVA AI
- 価格一覧
- 店舗一覧
- 買取査定
- AI回答テスト
- 会社概要
- 開発ログ

## 構成

このリポジトリには Web サイト・データベース・AI ゲートウェイのコードを公開しています。価格収集システム、本番環境の設定、AI モデルの呼び出し部分は非公開です。非公開側の作業量は [docs/PRIVATE_ACTIVITY.md](docs/PRIVATE_ACTIVITY.md) に日付ごとに記録しています。

| ディレクトリ | 内容 |
|------|------|
| `frontend/` | 会社サイトと NOVA AI の画面（React + Vite） |
| `backend/app/web/` | 価格・商品・店舗・会員・管理画面の API（FastAPI） |
| `backend/app/pricing/` | 市場平均、コンセンサス価格、Kライン、標準商品カタログ |
| `backend/app/db/` | テーブル定義、システム別のデータベース権限、移行コマンド |
| `backend/app/ai_gateway/` | AI の API、利用回数、質問の前処理（機種・容量・台数の判定と価格選択） |
| `backend/app/ai_gateway/answers/` | AI のプロンプト、価格の根拠から作るローカル回答（日本語・中国語・英語） |
| `plugins/` | 単独で使える AI ツール 4 種：見積もり文の構造化、AI 回答の採点、価格の外れ値検出、質問の分類（[一覧](plugins/README.md)） |

`scripts/private_activity.py` は非公開リポジトリの履歴から作業記録を作ります（ファイル名やコードは出しません）。

詳しくは [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) と [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) を参照してください。

## NOVA 技術リリース履歴

技術更新の記録は、ウェブ版の [NOVA 技術リリース履歴](https://novatekku.com/development) に統一しています。

## セキュリティ

脆弱性を見つけた場合は、Issue に書かずに `SECURITY.md` の手順で非公開に報告してください。依存パッケージの監査や権限の分離など、続けている対策もそこにまとめています。

## ライセンス

Copyright © 2024–2026 NOVA AI. All rights reserved.

本リポジトリは開発記録の保存・閲覧を目的として公開しています。許可なく複製、転載、改変、配布、利用することはできません。詳細は `LICENSE` をご確認ください。

---

- **運営**: ノーヴァテック株式会社
- **技術**: LIU ZQ（中） MORITA（日）
- **問い合わせ**: info@novatekku.com
