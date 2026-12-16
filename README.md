# ui

有限会社MARUTA の業務用画面（UI）をまとめたリポジトリです。

## gyomu-hub（業務ハブ）
やること・自動処理・資料リンクを1画面にまとめるツールです。Python（標準ライブラリのみ）で動かし、Chromeで開きます。

- 起動：`gyomu-hub/起動.bat`（Windows）または `gyomu-hub/起動.command`（Mac）
- データは `gyomu-hub/data.json` に保存され、`backup/` に控えが残ります（どちらもリポジトリには入れません）
- 最初のデータは `seed.json` があればそこから作り、なければ空で始まります
- `build_artifact.py`：同じ画面を、Claude上で操作できる1ファイルのページ（`artifact/index.html`）に変換します

## ichigen-kanri（一元管理）
在庫（ロット）・製造（歩留まり）・出荷（不定貫）・お金（90日の資金見通し）・トレース・マスタを扱う1ファイルのページです。Claude のアーティファクトとして公開し、データベース機能に保存します。

- `index.html`：画面の本体
- `seed/make_seed.py`：倉庫の在庫明細 `seed/lots.tsv` から、データベースに入れる初期データ（`seed/docs/`）を作ります
