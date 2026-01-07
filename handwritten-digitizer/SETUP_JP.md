# 🚀 稼働方法ガイド（日本語）

## 📍 このアプリケーションについて

### どこで動くの？
- **あなたのローカルPC**（Windows/Mac/Linux）
- ブラウザ経由でアクセス（http://localhost:8501）
- インターネット接続は **Gemini/OpenAI API呼び出し時のみ** 必要

### 何の言語？
- **Python 3.10以上**

### どうやって動かすの？
以下の手順に従ってください。

---

## 🛠️ セットアップ手順

### ステップ1: Python環境の確認

```bash
python --version
# または
python3 --version
```

**3.10以上**であることを確認。なければ [python.org](https://www.python.org/downloads/) からインストール。

### ステップ2: プロジェクトディレクトリに移動

```bash
cd handwritten-digitizer
```

### ステップ3: 仮想環境を作成（推奨）

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

仮想環境が有効化されると、プロンプトが `(venv)` で始まります。

### ステップ4: 依存パッケージをインストール

```bash
pip install -r requirements.txt
```

約1-2分かかります。

### ステップ5: APIキーを設定

#### 5-1. .envファイルを作成

**Windows:**
```bash
copy .env.template .env
notepad .env
```

**Mac/Linux:**
```bash
cp .env.template .env
nano .env
# または vim .env / code .env
```

#### 5-2. APIキーを記入

```env
GEMINI_API_KEY=ここにGeminiのAPIキー
OPENAI_API_KEY=ここにOpenAIのAPIキー
```

#### 5-3. APIキーの取得方法

**Gemini API Key:**
1. https://makersuite.google.com/app/apikey にアクセス
2. Googleアカウントでログイン
3. 「Create API Key」をクリック
4. キーをコピーして `.env` に貼り付け

**OpenAI API Key:**
1. https://platform.openai.com/api-keys にアクセス
2. OpenAIアカウントでログイン
3. 「Create new secret key」をクリック
4. キーをコピーして `.env` に貼り付け

### ステップ6: アプリケーションを起動

```bash
streamlit run app.py
```

**成功すると：**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

ブラウザが自動的に開きます。開かない場合は `http://localhost:8501` を手動で開いてください。

---

## 📖 使い方

### 1. 手書きノートをアップロード

1. **「📤 Upload」タブ**を開く
2. 画像をドラッグ&ドロップ または 「Browse files」
3. プレビューが表示される
4. **「🔄 Convert to Markdown」**をクリック
5. 数秒待つと右側に変換結果が表示される
6. 「📥 Download Markdown」でダウンロード可能

**対応画像形式:** JPG, JPEG, PNG, WebP

### 2. ノートを検索

1. **「🔍 Search」タブ**を開く
2. 検索ボックスに質問や単語を入力
   - 日本語: 「微分方程式」
   - 英語: 「calculus derivative」
   - ポルトガル語: 「equação diferencial」
3. **「🔍 Search」**をクリック
4. 類似度順に結果が表示される

### 3. 数式からPythonコードを生成

1. **「🧮 Math Code」タブ**を開く
2. 入力方法を選択:
   - **Enter LaTeX:** LaTeX式を直接入力
   - **Extract from Note:** 既存のノートから抽出
3. **「⚡ Generate Code」**をクリック
4. Pythonコードが生成される
5. **「▶️ Run Code」**で実行
6. **「📥 Download Code」**でダウンロード

### 4. 自動監視モード（Watch Folder）

1. サイドバーの **「Start Watcher」**をクリック
2. `data/inbox/` フォルダに画像ファイルをコピー
3. 自動的に：
   - 画像を変換
   - データベースに保存
   - `data/archive/` に移動

**使用例:**
```bash
# 別ターミナルで
cp ~/Downloads/note.jpg handwritten-digitizer/data/inbox/
# → 自動処理される
```

---

## ⚠️ トラブルシューティング

### エラー: `ModuleNotFoundError`

**原因:** パッケージがインストールされていない

**解決方法:**
```bash
pip install -r requirements.txt
```

### エラー: `GEMINI_API_KEY not found`

**原因:** `.env` ファイルが正しく設定されていない

**解決方法:**
1. `.env` ファイルが `app.py` と同じフォルダにあるか確認
2. APIキーが正しく記入されているか確認
3. Streamlitを再起動

### エラー: `ChromaDB` 関連エラー

**解決方法:**
```bash
rm -rf data/database/*  # データベースをクリア
streamlit run app.py     # 再起動
```

### ブラウザが開かない

**解決方法:**
手動で http://localhost:8501 にアクセス

### ポートが使用中

**エラー:** `Port 8501 is already in use`

**解決方法:**
```bash
# 別のポートを指定
streamlit run app.py --server.port 8502
```

---

## 🔧 CLI単体テスト

各モジュールは単体でもテスト可能：

### 画像変換テスト
```bash
python core/converter.py path/to/image.jpg
```

### インデックステスト
```bash
python core/indexer.py
```

### コード生成テスト
```bash
python core/code_gen.py
```

### Watch Folderサービス起動
```bash
python core/watcher.py
# Ctrl+Cで停止
```

---

## 📂 ディレクトリ構造

```
handwritten-digitizer/
├── app.py                  # ← これを起動
├── config.yaml             # 設定ファイル
├── .env                    # APIキー（自分で作成）
├── requirements.txt        # 依存パッケージリスト
├── core/                   # コアモジュール
│   ├── converter.py        # 画像→Markdown変換
│   ├── indexer.py          # 検索機能
│   ├── code_gen.py         # コード生成
│   └── watcher.py          # 自動監視
├── utils/                  # ユーティリティ
│   └── prompt_templates.py # AIプロンプト
└── data/                   # データフォルダ
    ├── inbox/              # 監視対象フォルダ
    ├── archive/            # 処理済み画像
    └── database/           # ChromaDB（自動生成）
```

---

## 💡 Tips

### 仮想環境の停止
```bash
deactivate
```

### Streamlitキャッシュクリア
アプリ内で `C` キーを押す → 「Clear cache」

### 設定のカスタマイズ
`config.yaml` を編集して動作を調整可能：
- 言語の追加・削除
- ファイルサイズ上限
- 検索結果数
- タイムアウト時間

---

## 🎓 使用例

### 例1: 大学の講義ノートをデジタル化

1. 講義後、ノートを撮影（スマホでOK）
2. PCに転送
3. Uploadタブで一括変換
4. 「微分」「積分」などで検索可能に

### 例2: 複数の数学問題を自動処理

1. Watch Folderを起動
2. 問題集のページを連続撮影
3. `inbox/` にコピー
4. 自動的に全ページが変換・保存
5. Searchで問題を検索

### 例3: 数式からグラフ描画コード生成

1. Math Codeタブ
2. LaTeX入力: `f(x) = x^2 + 3x - 5`
3. Generate Code
4. Run Code → グラフ表示

---

## 📞 サポート

問題が解決しない場合：
1. エラーメッセージ全文をコピー
2. `python --version` の出力
3. `pip list` の出力
4. 実行したコマンド履歴

を確認してください。

---

**起動コマンドまとめ:**
```bash
cd handwritten-digitizer
source venv/bin/activate  # Mac/Linux
# または venv\Scripts\activate  # Windows
streamlit run app.py
```

**停止方法:** Ctrl+C
