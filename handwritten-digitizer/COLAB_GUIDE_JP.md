# 📓 Google Colab 使い方ガイド

Google Colabで**AI-Powered Note Digitizer**を動かす方法を説明します。

---

## 🌟 Google Colabとは？

- Googleが提供する**無料のJupyter Notebook環境**
- ブラウザだけで動作（インストール不要）
- GPU/TPUも無料で使える（このアプリでは不要）
- Pythonコードをセルごとに実行できる

---

## 🚀 クイックスタート（5分で起動）

### ステップ1: Colabでノートブックを開く

1. **ノートブックをダウンロード**
   - [`AI_Note_Digitizer_Colab.ipynb`](./AI_Note_Digitizer_Colab.ipynb) をダウンロード

2. **Google Colabにアップロード**
   - https://colab.research.google.com/ にアクセス
   - 「ファイル」→「ノートブックをアップロード」
   - ダウンロードした `.ipynb` ファイルを選択

または

3. **GitHubから直接開く**（推奨）
   ```
   https://colab.research.google.com/github/あなたのユーザー名/test_repo/blob/main/handwritten-digitizer/AI_Note_Digitizer_Colab.ipynb
   ```

### ステップ2: APIキーを準備

#### Gemini API Key
1. https://makersuite.google.com/app/apikey にアクセス
2. 「Create API Key」をクリック
3. キーをコピー（後で使います）

#### OpenAI API Key
1. https://platform.openai.com/api-keys にアクセス
2. 「Create new secret key」をクリック
3. キーをコピー（後で使います）

### ステップ3: ノートブックを実行

1. **上から順番にセルを実行**
   - セルの左にある▶️ボタンをクリック
   - または `Shift + Enter` で実行

2. **Step 1: Install Dependencies**
   - 約2-3分かかります
   - 完了まで待つ

3. **Step 2: Set API Keys**
   - **方法A（推奨）**: Colab Secrets を使う
     - 左サイドバーの🔑アイコンをクリック
     - 「Add new secret」をクリック
     - Name: `GEMINI_API_KEY`, Value: （コピーしたキー）
     - Name: `OPENAI_API_KEY`, Value: （コピーしたキー）
     - セルを実行

   - **方法B**: 直接入力
     - セルを実行すると入力プロンプトが表示される
     - キーを貼り付け（表示されません）

4. **Step 3〜6: プロジェクト構築**
   - 各セルを順番に実行
   - エラーがなければOK

---

## 📝 使い方

### 方法1: セルで直接テスト（簡単）

#### 画像を変換
**Step 7** のセルを実行：
```python
from google.colab import files
uploaded = files.upload()  # ← ファイル選択画面が表示される
```

1. 「ファイルを選択」をクリック
2. 手書きノートの画像を選択
3. 自動的に変換→Markdown表示

#### 検索
**Step 8** のセルを実行：
```python
query = input("検索語を入力: ")  # ← 入力ボックスが表示される
```

1. 「微分方程式」「calculus」などを入力
2. 類似ノートが表示される

#### 数式→コード
**Step 9** のセルを実行：
```python
latex_expr = input("LaTeX式を入力: ")
# 例: \int_0^\pi \sin(x) dx
```

1. LaTeX式を入力
2. Pythonコードが自動生成
3. 「y」を入力すると実行

---

### 方法2: Streamlit Web UI（本格的）

**Step 10** のセルを実行：

```python
!npx localtunnel --port 8501
```

**出力例:**
```
your url is: https://abc123.loca.lt
```

#### アクセス方法

1. **URLをクリック**
   - `https://abc123.loca.lt` のようなURLが表示される

2. **初回アクセス時**
   - 「Click to Continue」が表示される
   - クリックして進む
   - IP確認画面が出ることがある→「Continue」

3. **Streamlitアプリが開く**
   - 📤 Upload: 画像アップロード＆変換
   - 🔍 Search: セマンティック検索
   - 🧮 Math Code: 数式→コード生成

#### トラブルシューティング

**URLが開かない:**
- 5秒待ってからアクセス
- セルを再実行

**Streamlitが起動しない:**
- ランタイムを再起動: 「ランタイム」→「ランタイムを再起動」
- Step 1から再実行

---

## 💾 データの永続化（重要！）

**Colabのセッションは90分で切れます**。データを保存しないと消えます。

### Google Driveに保存

**Step 11（オプション）** を実行：

```python
from google.colab import drive
drive.mount('/content/drive')  # ← Google Driveをマウント
```

1. 認証画面が表示される
2. Googleアカウントでログイン
3. 「許可」をクリック

**バックアップ実行:**
```python
# データをGoogle Driveにコピー
shutil.copytree('data/database', '/content/drive/MyDrive/note_digitizer_backup/database')
```

**次回復元:**
```python
# Google Driveから復元
shutil.copytree('/content/drive/MyDrive/note_digitizer_backup/database', 'data/database')
```

---

## 🎯 実践例

### 例1: 大学ノートをデジタル化

1. **ノートを撮影**（スマホでOK）
2. **PCに転送**
3. **Step 7で画像アップロード**
4. **変換されたMarkdownをコピー**
5. **Notion、Obsidianなどに貼り付け**

### 例2: 複数の問題集ページを一括処理

```python
# カスタムセルを追加
from google.colab import files
uploaded = files.upload()  # 複数ファイル選択可能

for filename in uploaded.keys():
    result = converter.convert_image(filename)
    if result['metadata']['success']:
        doc_id = indexer.add_note(result['markdown'], result['metadata'])
        print(f"✅ {filename} → {doc_id}")
```

### 例3: LaTeX式からグラフ描画

**Step 9** で以下を入力：
```latex
f(x) = x^2 - 4x + 3
```

生成されたコードに追加：
```python
import matplotlib.pyplot as plt
x = np.linspace(0, 5, 100)
y = x**2 - 4*x + 3
plt.plot(x, y)
plt.show()
```

実行すると**グラフが表示される**！

---

## ⚙️ カスタマイズ

### 設定の変更

`config.yaml` を編集（Step 4のセル）:

```yaml
# 言語を追加
languages:
  - "Japanese"
  - "English"
  - "Portuguese"
  - "Korean"  # ← 追加

# 画像サイズ上限を変更
processing:
  max_image_size_mb: 20  # 10 → 20に変更

# 検索結果数を変更
search:
  top_k: 20  # 10 → 20に変更
```

### プロンプトの変更

`utils/prompt_templates.py` を編集（Step 5のセル）:

```python
CONVERTER_SYSTEM_PROMPT = """
あなたは日本語専門の学術アーキビストです。
# ← 英語プロンプトを日本語に変更可能
"""
```

---

## 🔧 トラブルシューティング

### エラー: `ModuleNotFoundError`

**原因**: パッケージがインストールされていない

**解決**:
```python
!pip install --upgrade google-generativeai openai chromadb streamlit
```

### エラー: `GEMINI_API_KEY not found`

**原因**: APIキーが設定されていない

**解決**:
1. Step 2のセルを再実行
2. または環境変数を手動設定:
   ```python
   import os
   os.environ['GEMINI_API_KEY'] = 'あなたのキー'
   os.environ['OPENAI_API_KEY'] = 'あなたのキー'
   ```

### エラー: ChromaDB関連

**解決**:
```python
# データベースを削除して再作成
!rm -rf data/database/*
indexer.rebuild_index()
```

### Streamlitが403エラー

**原因**: localtunnelの制限

**解決**:
1. セルを停止（■ボタン）
2. 再実行
3. 新しいURLが生成される

### セッションがタイムアウト

**対策**:
- **Google Colab Pro** を契約（$9.99/月）→ 24時間セッション
- **定期的にセルを実行**してセッションを維持
- **Google Driveにバックアップ**して次回復元

---

## 📊 パフォーマンス

### 処理時間の目安

| 処理 | 時間 |
|------|------|
| 初回セットアップ | 2-3分 |
| 画像変換（1枚） | 3-10秒 |
| 検索 | 1-2秒 |
| コード生成 | 2-5秒 |
| Streamlit起動 | 5-10秒 |

### コスト（APIキー）

- **Gemini API**: 無料枠あり（月60リクエスト）
- **OpenAI Embeddings**: $0.00002 / 1000トークン（激安）

**概算**: 月100画像変換 → 約$1-2

---

## 💡 Tips

### 1. キーボードショートカット

- `Shift + Enter`: セル実行
- `Ctrl + M, B`: 下に新しいセルを追加
- `Ctrl + M, D`: セルを削除
- `Ctrl + M, A`: 上に新しいセルを追加

### 2. GPU不要

このアプリはCPUで十分です。
「ランタイム」→「ランタイムのタイプを変更」→「None」でOK。

### 3. 複数ファイル同時アップロード

```python
from google.colab import files
uploaded = files.upload()  # Ctrl+クリックで複数選択可能
```

### 4. Markdown結果をダウンロード

```python
from google.colab import files

# 変換結果をファイルに保存
with open('converted_note.md', 'w') as f:
    f.write(result['markdown'])

# ダウンロード
files.download('converted_note.md')
```

### 5. 画像を直接URLから読み込み

```python
import urllib.request
url = "https://example.com/handwritten_note.jpg"
urllib.request.urlretrieve(url, "temp_image.jpg")
result = converter.convert_image("temp_image.jpg")
```

---

## 🆚 ローカル実行 vs Colab

| 項目 | ローカル | Colab |
|------|----------|-------|
| セットアップ | 複雑 | 簡単 |
| 実行速度 | 速い | やや遅い |
| データ永続性 | 永続 | 揮発性（要バックアップ） |
| GPU | 自前 | 無料提供 |
| コスト | 電気代のみ | 無料（Pro: $9.99/月） |
| おすすめ | 開発・本番 | テスト・一時利用 |

---

## 📚 参考リンク

- **Google Colab 公式**: https://colab.research.google.com/
- **Gemini API**: https://makersuite.google.com/
- **OpenAI API**: https://platform.openai.com/
- **本プロジェクトREADME**: [README.md](./README.md)
- **ローカルセットアップ**: [SETUP_JP.md](./SETUP_JP.md)

---

## 🎓 次のステップ

1. **基本操作をマスター**
   - Step 7〜9で各機能をテスト

2. **実際のノートで試す**
   - 講義ノート、問題集などをアップロード

3. **Streamlit UIを使う**
   - より直感的な操作が可能

4. **カスタマイズ**
   - プロンプト、設定を自分好みに

5. **ローカル環境に移行**
   - 本格運用にはローカル推奨

---

**Good Luck! 📝✨**

質問があれば、このガイドを参照してください。
