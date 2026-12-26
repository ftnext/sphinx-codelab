# sphinx-codelab

[English](README.md) | 日本語

同じ reStructuredText 原稿を、通常の HTML と、手順を一つずつ進めるハンズオン教材（Codelab）の両方にビルドする Sphinx 拡張です。テーマは切り替えず、ビルダーだけを切り替えます。

## 使い方

このリポジトリをローカルでチェックアウトし、ドキュメントをビルドする環境にインストールします。

```sh
uv pip install /path/to/sphinx-codelab
```

`docs/conf.py` の既存の `extensions` に `sphinx_codelab` を追加します。`html_theme` の変更は不要です。

```python
extensions = ["sphinx_codelab"]
```

```sh
uv run sphinx-build -W -b html docs build/html
uv run sphinx-build -W -b codelab docs build/codelab
```

このリポジトリの `docs/` はそのままビルドできるサンプルです。`build/html/index.html` と `build/codelab/index.html` を開いて比べられます。Codelab の「準備」から「次へ」で「実行」に移り、ブラウザの「戻る」で「準備」に戻ります。一覧の「結果の確認」リンクは直接その節を開きます。

## 教材の書き方

- 1 文書が 1 教材です。文書タイトル直下の節（通常の HTML で `h2` 相当）が Stage になります。タイトルは常に見え、最初の節より前の導入文は Stage 1 と一緒に表示されます。
- 下位の節やコード、注釈などは所属する Stage に残ります。Stage がなければ通常表示です。専用のディレクティブやラベル、見出し記号はありません。
- Stage 移動には Sphinx の既存 ID を使います。文書間は従来どおり `toctree` や相互参照から移動し、最後の Stage から次の文書には自動遷移しません。
- 「全文表示」で全 Stage を表示できます。印刷時や JavaScript が無効な場合も全文が読めます。
- Alabaster などで本文の左に既存のサイドバーがある場合は、Stage があるページに限り、プロジェクトのホームへのロゴやタイトルのリンクを残し、ほかの項目を Stage 一覧と表示切替ボタンで置き換えます。左のサイドバーがない場合は本文の横に一覧を表示し、狭い画面では本文の上に表示します。JavaScript が無効な場合はテーマ本来のサイドバーをそのまま表示します。

## 動作確認と制約

Sphinx 8.1.3、Alabaster 1.0.0、Playwright の Chromium で動作確認しました。Sphinx の標準 HTML 構造とスクリプト・スタイルの読み込みを前提としており、すべてのテーマや MyST での動作は保証していません。検索語からの Stage 選択、進捗の保存、ページ単位の有効化には対応していません。

ほかの拡張が `app.add_node(..., html=(visit, depart))` で登録したノードは Codelab でも描画できます。同じノードに `codelab=` の登録がある場合は、そちらを優先します。ただし、拡張が `builder.name == "html"` のときだけ処理を行う場合、その処理は Codelab では実行されません。HTML 系ビルダーを対象にするには `builder.format == "html"` を使用してください。

テストを再現するには、リポジトリのルートで実行します。

```sh
uv sync --extra dev
uv run python -m playwright install chromium
uv run pytest -v
```

Linux でブラウザに必要なシステムライブラリがない場合は、インストールコマンドに `--with-deps` を追加します。