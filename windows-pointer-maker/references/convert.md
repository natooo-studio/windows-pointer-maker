# 変換ツール
Python 3.10+ と Pillow が必要。Pillow がなければ環境の許可された方法で導入する。入力PNGは透明部分のある正方形で、すべてのアニメーション差分は同じ大きさ。元を切り抜く場合はホットスポットも同じオフセットで調整してから渡す。

## 素材シートを切り分ける
通常はコマンド実行環境のPython/Pillowで画像を開き、実際に確認したセルごとの境界で `Image.crop((left, top, right, bottom))` を使う。切り分けた画像をRGBAの正方形キャンバスに透明余白で配置し、クリック位置を余白と切り出し位置に合わせて再計算する。隣の素材の混入、透明領域、フレーム順序、役割と名前の対応を確認する。切り分けや梱包にnode_repl/JavaScriptを使う必要はない。画像が不均等な配置なら均等グリッドを決めつけない。

作業用JSONの例（パスはJSONの場所から相対、絶対パスも可）:
```json
{
  "cursors": [
    {"role": "normal", "mode": "static", "frames": ["normal.png"], "hotspot": [60, 40], "sizes": [32, 48, 64, 96, 128, 192, 256]},
    {"role": "busy", "mode": "animated", "frames": ["busy-1.png", "busy-2.png", "busy-3.png"], "hotspot": [256, 256], "sizes": [32, 48, 64, 96, 128, 192, 256], "durations_ms": [150, 150, 300]}
  ]
}
```
ホットスポットの数字は例であり実素材を見て決める。durations_ms はフレーム数と同数、実際のANIでは1/60秒単位になる。サイズは16〜256px、標準は32,48,64,96,128,192,256の7サイズ。sizesを省略すれば7サイズすべてが1つのCURまたはANI内に格納される。元PNGは最大サイズ以上、推奨512px以上。任意の組み合わせで役割を選ぶ。

```bash
python /absolute/skill/path/scripts/build_cursors.py config.json output-new-folder
```

出力: Windows日本語表示名.curまたはWindows日本語表示名.ani（例：通常選択.cur、ビジーです.ani。JSONでは英語の役割IDを使用）、result.json（各サイズのホットスポット・時間）、preview.html、size-preview.png、および納品用 cursor-pack.zip。利用者に渡すのはZIPだけ。一括読み込み用フォルダには役割別ポインターを各1個だけ置き、HTMLはZIP直下、資料と元PNGを別フォルダに分ける。HTMLはオフラインで動き、実践モードと12種類の一覧を切り替え可。生成済みの役割だけ差し替え、その他はWeb標準CSSポインターで表示。HTMLはCUR/ANIの実際の読み込み試験ではなく、同じPNG転写・縮尺・タイミングによる視覚確認。Windowsでの読み込みは別途試す。複数サイズのANIは結合版を一括読み込み用に格納し、同じ素材・ホットスポット・再生時間のサイズ別ANIを Windows設定用_ANI/サイズ/Windows日本語表示名.ani に自動収録する。実機試用では結合版の設定に失敗し、分割版は設定できた。新規ファイルについては未確認と確認済みを区別する。PNGが透明でない、異なるアニメーション寸法、重複役割、無効な座標、既存出力ディレクトリはエラーにする。まず小さい実寸での可読性をレビューすること。

技術根拠: Microsoft [About Cursors](https://learn.microsoft.com/en-us/windows/win32/menurc/about-cursors)、[Using Cursors](https://learn.microsoft.com/en-us/windows/win32/menurc/using-cursors)、[RIFF ANI仕様（Microsoft資料）](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/Docs/RIFFNEW.pdf#page=9)。CURは32-bit BGRA DIBと1-bit AND mask、ホットスポットを持つ。ANIは同一形式の各CURをRIFF ACONのLIST fram内に格納し、時間をjiffiesで指定する。

## 付属ファイルに直接アクセスできない場合（ChatGPTのテキスト専用スキル読み込み）

通常は `scripts/build_cursors.py` と `assets/preview.html` をそのまま利用する。一方、Markdownだけを読み込める環境ではこの2ファイルの取得に失敗することがある。この場合は、公開URLを探したり変換プログラムを再実装したりせず、このスキルの [runtime_files.md](runtime_files.md) を読み込む。これは同じ2ファイルの検証可能なテキスト形式の控えで、別途ユーザーにファイルを求める必要はない。

- skills.read等、利用環境のスキルリソース読み取り機能で `references/runtime_files.md` の全文を取得する。分割されたページには最後までアクセスし、元のテキストを完全に保存する。
- 取得した内容をそのまま `runtime_files.md` として作業用の新規フォルダに保存する。実行環境にツールがある場合は、手で転記せず取得したテキストをそのままファイルに書き出す。
- 下記の復元操作をそのフォルダで行う。ハッシュが一致しない場合は、生成を始めずに取得漏れを確認する。

```python
from pathlib import Path
import base64, hashlib, io, re, zipfile
text = Path("runtime_files.md").read_text(encoding="utf-8")
expected = re.search(r"Archive SHA-256: `([0-9a-f]{64})`", text).group(1)
body = re.search(r"```base64\s*([A-Za-z0-9+/=\s]+)```", text).group(1)
raw = base64.b64decode("".join(body.split()), validate=True)
assert hashlib.sha256(raw).hexdigest() == expected, "runtime payload incomplete"
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert set(z.namelist()) == {"scripts/build_cursors.py", "assets/preview.html"}
    for name in ("scripts/build_cursors.py", "assets/preview.html"):
        path = Path("cursor-runtime") / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(z.read(name))
```

復元した `cursor-runtime/scripts/build_cursors.py` を通常の変換コマンドと同じ引数で実行する。`assets/preview.html` は隣のサブフォルダに置かれるため、スクリプトは同じ処理を行える。元のファイルが直接利用できる環境では復元は不要。新規フォルダに復元し、既存ファイルを上書きしない。
