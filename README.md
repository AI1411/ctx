# ctx

AI に渡すコードを、指定したトークン数に収まるように選び、1つの Markdown ファイルにまとめます。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/ctx
brew test ai1411/tap/ctx
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make check
```

</details>

## 拡張機能

`pack` は予算を超える TS / TSX ファイルから、明示的な戻り型を持つ名前付き export 関数の宣言を抽出し、再計測します。抽出不能の場合は理由を表示します。

## 認証まわりの変更をレビューに出す

```sh
ctx pack . --focus "ユーザー認証" --budget 20k
```

```text
Budget       20,000 tokens
Estimated    17,640 tokens

Full         src/auth/login.ts
Full         tests/auth/login.test.ts
Signatures   src/users/repository.ts
Excluded     .env.local

Output       context.md
```

ログイン処理とテストは全文を残し、呼び出し先の大きなモジュールは関数の定義情報だけに絞る想定です。トークン数はモデルや分割方法によって変わります。

## 共有前の確認

出力先はローカルの `context.md` です。外部サービスへの送信は行わない設計です。自動マスキングには見落としがあり得るため、共有前に認証情報や個人情報が含まれていないか確認してください。

## 開発計画

- [x] `.gitignore` と機密ファイルの除外規則を適用し、ファイル別の推定トークン数を表示する
- [x] Git の差分と依存関係から、優先して収録するファイルを選ぶ
- [x] 予算に応じて全文とシグネチャを切り替え、除外した理由を記録する
- [x] API キーなどの機密情報を検出してマスクする

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/ctx/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 入力ファイルの収集と除外を実装する](https://github.com/AI1411/ctx/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 機密情報を収録前にマスクする](https://github.com/AI1411/ctx/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 ファイル別のトークン数を見積もる](https://github.com/AI1411/ctx/issues/3) | R02 |
| P0 | [R04](docs/requirements.md#r04) | [#4 検索語と Git 差分で収録順を決める](https://github.com/AI1411/ctx/issues/4) | R02 |
| P0 | [R05](docs/requirements.md#r05) | [#5 予算内の Markdown を安全に保存する](https://github.com/AI1411/ctx/issues/5) | R03、R04 |
| P1 | [R06](docs/requirements.md#r06) | [#6 全文が入らない場合に関数シグネチャを抽出する](https://github.com/AI1411/ctx/issues/6) | R05 |

## 操作例

### 保存せずに収録内容と予算をプレビューする

```sh
ctx pack . --budget 20k --dry-run
```

実行時と同じ選定処理で全文・宣言のみ・除外の件数、概算トークン数、残り予算を示す。

### 出力ファイル名を用途別に指定できるようにする

```sh
ctx pack . --budget 20k --output auth-review.md
```

指定先に保存して実際のパスを表示し、その出力先自身は収録しない。

### ファイルが選ばれた理由をファイルごとに説明する

```sh
ctx pack . --focus login --budget 8k --explain
```

検索語一致・変更中・参照先の加点と、採否決定時点の残り予算を表示する。

### 予算不足時に収録に必要な最小予算を案内する

```sh
ctx pack . --budget 1
```

候補がある場合は見出しなども含めて最小の収録候補に必要な概算と再実行例を示す。

### 出力を要約して共有前の確認点をまとめる

```sh
ctx pack . --budget 12k --quiet
```

ファイル単位のログを抑え、保存先・収録数・使用予算・マスク総数を末尾に表示する。
