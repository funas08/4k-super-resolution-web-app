# 4K Super-Resolution Web App

A local web application that uses Real-ESRGAN to upscale 16:9 images to 4K (3840x2160).

## 1. ディレクトリ構成

- `backend/`
  - `app.py`: FastAPI エントリポイントと API ルート定義
  - `image_utils.py`: 画像読み込み、アスペクト比検証、4K リサイズ、バイナリ変換
  - `sr_model.py`: `RealESRGANer` を使った超解像推論エンジン
- `frontend/`
  - `package.json`: React + Vite の依存定義
  - `tsconfig.json`: TypeScript 設定
  - `vite.config.ts`: Vite 設定
  - `index.html`: アプリの HTML テンプレート
  - `src/`
    - `main.tsx`: React アプリ起動
    - `App.tsx`: 画像アップロード、進捗表示、プレビュー、ダウンロード UI
    - `styles.css`: UI スタイル
- `weights/`: Real-ESRGAN モデル重みの保存ディレクトリ（大きいため本リポジトリには含めず、Git で無視します）
- `requirements.txt`: Python バックエンド依存
- `Dockerfile`: コンテナビルド定義
- `docker-compose.yml`: ローカル起動用 Compose 設定

## 2. セットアップ手順

### ローカル開発

> 推奨 Python バージョン: `3.11` または `3.12`

Python 3.11/3.12 がインストールされていない場合は、https://www.python.org/downloads/ からインストールしてください。

1. Python 仮想環境を作成

```powershell
cd c:\Users\funas\Documents\project3
py -3.11 -m venv realesrgan-4k-env
.\realesrgan-4k-env\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

> `.venv` は古い仮想環境なので、`realesrgan-4k-env` を使うようにしてください。 `.venv` は Git に含める必要はありません。

2. フロントエンド依存をインストール

```powershell
cd frontend
npm install
```

3. Real-ESRGAN モデル重みを配置（オプション）

- [RealESRGAN_x4plus.pth](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.3.0/RealESRGAN_x4plus.pth) をダウンロード
- `weights/RealESRGAN_x4plus.pth` に保存

> `weights/` は大きなモデルファイルを含むため、`.gitignore` で無視します。Git リポジトリには重みファイルを含めません。

```powershell
# PowerShell の場合
$ProgressPreference = 'SilentlyContinue'
Invoke-WebRequest -Uri "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.3.0/RealESRGAN_x4plus.pth" -OutFile "weights/RealESRGAN_x4plus.pth"
```

### 実行方法

#### バックエンド単体

```powershell
cd c:\Users\funas\Documents\project3
.\realesrgan-4k-env\Scripts\Activate.ps1 
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

#### フロントエンド単体

```powershell
cd c:\Users\funas\Documents\project3\frontend
npm run dev
```

API 呼び出しの場合、環境変数で設定:

```powershell
$env:VITE_API_BASE_URL = "http://localhost:8000"
npm run dev
```

#### Docker で実行

```powershell
docker-compose up --build
```

ブラウザで `http://localhost:8000` を開きます。

## 3. 動作とエラーハンドリング

- 画像は `PNG` / `JPEG` のみ許可
- アスペクト比が 16:9 でない場合、即座にエラーを表示
- ファイルアップロード中・サーバー処理中のプログレス表示
- 処理完了後に 4K 画像をプレビュー表示
- `PNG` または `JPEG` を選択してダウンロード可能
- バックエンドは GPU（CUDA）が利用可能なら使用、なければ CPU で動作
- フロントエンド・バックエンド両側でエラーをハンドリング

## 4. モデルと処理について

### sr_model.py の実装

- `RealESRGANer` クラスを使用して超解像処理を実行
- PIL 画像 → OpenCV BGR → 推論 → RGB に変換して返却
- モデル重みは初回起動時に `weights/` ディレクトリにダウンロード
- GPU（CUDA）が利用可能なら自動的に使用

### 処理フロー

1. ユーザーが 16:9 画像をアップロード
2. バックエンドが画像ファイルを受け取り、アスペクト比を検証
3. Real-ESRGAN で 4 倍超解像（1 倍 4 倍アップスケール）
4. 結果を 3840x2160 にリサイズ
5. PNG / JPEG で返却

## 5. ライセンスと権利

- このリポジトリには、あなたが作成したアプリのソースコードが含まれます。
- Python ライブラリ `realesrgan` は BSD-3-Clause License で配布されており、依存関係の多くもオープンソースライセンスです。
- モデル重みは GitHub の Real-ESRGAN リリースページから取得するものであり、同ページに記載の利用条件に従う必要があります。
- ここで示したのは一般的なガイダンスであり、最終的な権利上の判断は法律専門家に相談してください。

## 6. トラブルシューティング

### Python バージョンエラー

`py -3.11` が見つからない場合:

```powershell
py --list
```

で利用可能なバージョンを確認してください。

### モデルダウンロード失敗

ネットワーク接続を確認して、初回起動時に十分な時間（初回は数分かかる場合があります）を確認してください。

### GPU が検出されない

CUDA 対応 GPU を持つ場合でも、PyTorch が GPU を検出しない場合は `requirements.txt` の `torch==2.1.0` を対応する CUDA 版に置き換えてください。

## 6. 追加メモ

- Docker で GPU を使用する場合、ホストに [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html) が必要です。


## Acknowledgements

This project uses Real-ESRGAN:
https://github.com/xinntao/Real-ESRGAN

Real-ESRGAN is licensed under the BSD 3-Clause License.