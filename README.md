# Windows Pointer Maker

[English](README.en.md) · [ポインター実験室](https://natooo-studio.github.io/windows-pointer-maker/) · [スキルをダウンロード（ZIP）](https://github.com/natooo-studio/windows-pointer-maker/raw/refs/heads/main/windows-pointer-maker.zip)

![Windows Pointer Maker：校正者ちゃんの12種類のポインター作例](docs/pointer-maker-readme.webp)

好きなキャラクター画像1枚から、Windows標準のカスタムマウスポインター（カーソル）を作るChatGPT／Codex用スキルです。常駐アプリを必要とせず、Windowsのマウス設定から適用できるファイルを生成します。macOSの標準設定への適用には対応しません。

## できること
- Windowsの標準ポインターのうち、実用的な12種類から、必要なものだけ選ぶ。
- 静止画（.cur）とループアニメーション（.ani）をポインターごとに選ぶ。
- キャラクターの特徴を参照し、役割ごとにキャラが操作を演じるポーズや表情、小物で素材を生成する。描き方・デフォルメは自由入力できる。一枚シートの切り分けはPython/Pillowで行う。
- クリック位置（ホットスポット）を指定し、既定で32・48・64・96・128・192・256pxの7サイズを1ファイル内に格納。
- 生成素材と同じフレームで実寸・拡大・明暗・アニメーションを試すHTMLをオフラインで生成。架空の画像編集アプリで実際に文字入力・移動・リサイズなどを操作でき、12種類の一覧でも個別に確認できます。
- Windowsに設定する方法を案内する。自動適用はWindowsに接続可能な環境で、変更前の確認を経て行う。

## すぐにAIへ頼む（登録不要）
このGitHubリポジトリのURLと、使いたいキャラクター画像1枚をAIに渡して、次のように頼んでください。

> このGitHubのWindows Pointer Makerを使って、添付キャラクターのWindows用カスタムポインターを作って。

AIがGitHubのファイルを取得しコードを実行できる環境なら、恒久的なスキル登録は不要です。一回だけ利用する場合は作業フォルダで構いません。

**AIへの導線:** まず [SKILL.md](windows-pointer-maker/SKILL.md) を読み、そこにある4ステップでユーザーに選択してもらってください。変換には [build_cursors.py](windows-pointer-maker/scripts/build_cursors.py) と [preview.html](windows-pointer-maker/assets/preview.html) が必要です。`windows-pointer-maker/` を同じ階層構造のまま取得し、[変換手順](windows-pointer-maker/references/convert.md) に従って実行します。環境がMarkdownしか読み取れない場合は同手順の [復元用データ](windows-pointer-maker/references/runtime_files.md) を利用してください。画像生成やコード実行、GitHubへのアクセスができない環境では、できない操作を明示してください。Windows設定の適用は別途明確な承認がある場合だけ行います。

## スキルとして登録する（繰り返し使う場合）

[登録用ZIPをダウンロード](https://github.com/natooo-studio/windows-pointer-maker/raw/refs/heads/main/windows-pointer-maker.zip)できます。
1. `windows-pointer-maker` フォルダ一式を取得する。ChatGPTでSkills → Add → Upload from your computerが利用できる場合は、スキルフォルダをまとめたZIPを登録する（[公式ヘルプ](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)、[OpenAIサポートのZIP案内](https://community.openai.com/t/codex-created-a-skill-can-i-get-chatgpt-to-use-it/1408796/8)）。Codexでは展開したフォルダをプロジェクトの `.agents/skills/` またはユーザーの `~/.agents/skills/` に置く（[公式ガイド](https://developers.openai.com/codex/skills/)）。利用環境によって登録画面や実行可能な機能が異なります。
2. 「windows-pointer-makerスキルでカスタムポインターを作りたい」と伝え、使いたいキャラ画像を1枚添付する。
3. 用途説明を見ながら作る役割だけを選ぶ。
4. 静止画／アニメーションを選ぶ。
5. 描き方を選択肢または自由入力で決める（追記も可）。
6. 素材を一枚のシートにまとめて生成するか、個別生成するか、おまかせかを選ぶ。
7. 納品されたZIPを展開し、preview.htmlを開くと今回生成したポインターが最初から表示されます。「一括読み込み用」を使って後から読み込み直すこともできます。Windowsのマウス設定の「ポインター」から対応するファイルを割り当てる。

素材を新規生成するには利用環境に画像生成機能が必要です。変換ツールだけを使う場合は既存の透過PNGで動作します。画像生成利用枠や料金は利用環境に依存します。

## 変換だけ使う
Python 3.10+ と Pillow（`python -m pip install Pillow`）を用意してください。

```bash
python windows-pointer-maker/scripts/build_cursors.py config.json output
```

設定例・座標の説明: [convert.md](windows-pointer-maker/references/convert.md)。入力PNGには透明部分と可視部分が必要です。納品物は `cursor-pack.zip` 1個です。展開すると「一括読み込み用」にポインター、直下にpreview.htmlと手順書、資料・素材フォルダに比較PNGと元画像が入っています。プレビューはブラウザ上の視覚的な再現であり、Windowsでの実ファイルの読み込み試験ではありません。Windows実機の確認は [windows.md](windows-pointer-maker/references/windows.md) を参照してください。

## Windowsで設定する方法

ZIPを解凍して、今後移動・削除しない場所に置きます。

### 使うファイルはどれ？
- **静止画（.cur）**：「一括読み込み用」から、使いたいファイルを選びます。
- **アニメーション（.ani）**：「Windows設定用_ANI」を開き、好みのサイズのフォルダから、ポインター1種類につき1ファイルだけ選びます。例：64pxのビジーなら `Windows設定用_ANI/64/ビジーです.ani`。

「一括読み込み用」のANIは実験室で試すためのものです。Windowsで読み込めないことがあるので、Windows設定用_ANIを使ってください。

### Windowsの設定
1. 設定 → アクセシビリティ → マウス ポインターとタッチ
2. 「ポインター画像をカスタマイズする」を開く。
3. 変えたいポインターの「参照」を押し、同じ名前のファイルを選ぶ。例：通常選択なら `通常選択.cur`。

上記が見つからない場合は、設定 → Bluetoothとデバイス → マウス → マウスの追加設定 → 「ポインター」タブ → 「参照」→「適用」または「OK」。

元に戻すには「リセット」を押すか、既定のポインターの組み合わせを選びます。設定したファイルは移動・削除しないでください。ポインター実験室にも同じ手順があります。

## デモを再生成
```bash
python examples/generate_demo.py demo-assets
python windows-pointer-maker/scripts/build_cursors.py demo-assets/config.json demo-output
```
`demo-output/preview.html` をブラウザで開くと、12種類のサンプルを試せます。デモの図形はコードで生成したオリジナル素材です。公開用試用ページは初期状態ではすべてWindows／ブラウザ側の標準ポインターを表示し、実際の生成物を含むHTMLは作成した役割だけ差し替えます。上部の「ポインターを読み込む」で、表のWindowsの日本語表示名をファイル名にした .cur / .ani（旧英語ID名も対応） を一括読み込みできます（例：通常選択.cur、ビジーです.ani）。一覧の「読み込む」からの個別指定も可能です（対応するBMP・PNG入りCURとCURフレームを含むANI、外部送信なし）。

## 素材とプライバシー
このリポジトリに掲載しているキャラクター画像は、公開許可を得た作例の合成画像1枚のみです。非公開の参照イラスト・元画像、PC設定、認証情報は含めません。生成したポインターを公開・再配布する場合は、参照画像やキャラクターに必要な権利を確認してください。

## ライセンス
[MIT License](LICENSE)。スキル・コードのライセンスと、利用者が提供するキャラクターや生成物の権利は別です。README掲載の校正者ちゃんの作例画像はMITライセンスの対象外です。
