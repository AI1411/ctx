# ctx

AI に渡すコードを、指定したトークン数に収まるように選び、1つの Markdown ファイルにまとめます。

> **開発状況**　[Blood](https://github.com/anomalyco/blood) で実装予定の CLI です。現在は設計段階で、以下のコマンドと出力は完成時のイメージです。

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

- [ ] `.gitignore` と機密ファイルの除外規則を適用し、ファイル別の推定トークン数を表示する
- [ ] Git の差分と依存関係から、優先して収録するファイルを選ぶ
- [ ] 予算に応じて全文とシグネチャを切り替え、除外した理由を記録する
- [ ] API キーなどの機密情報を検出してマスクする
