# Windows上での読み込み・設定

まずWindowsにファイルを置いた上で、Windows APIの LoadCursorFromFileW で絶対パスを読み込み、非NULLのハンドルになったことを確認できる。Python ctypesまたはPowerShell Add-TypeでAPIを呼ぶ場合は実際のWindows上で行い、既存ポインターを変更しない。読み込み失敗時はGetLastErrorを確認し、成功と報告しない。
公式: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-loadcursorfromfilew

## 手動で設定する
1. ZIPを解凍し、今後移動・削除しない場所に置く。
2. ファイルを選ぶ：静止画（CUR）は「一括読み込み用」から選ぶ。アニメーション（ANI）は「Windows設定用_ANI」から好みのサイズを選び、ポインター1種類につきファイルを1つだけ設定する。例：64pxのビジーなら「Windows設定用_ANI/64/ビジーです.ani」。一括読み込み用のANIは実験室でサイズ切替するためのもので、実機で設定できない例を確認済み。新規ファイルの動作は別途確認する。
3. Windows 11の設定 → アクセシビリティ → マウス ポインターとタッチ → ポインター画像をカスタマイズする → 変えたいポインターの「参照」 → 同じ名前のファイルを選ぶ。「リセット」で標準に戻せる。
4. この設定がない場合：設定 → Bluetoothとデバイス → マウス → マウスの追加設定 → 「ポインター」タブ → 変えたいポインター → 「参照」 → ファイル選択 → 「適用」または「OK」。元に戻すには既定のポインターの組み合わせを選ぶ。
5. 設定後はファイルを移動・削除しない。ポインター実験室ではWindowsの設定は変わらない。

この手順をREADME.txtと試用HTMLの設定方法ダイアログにも付ける。公式 https://support.microsoft.com/en-us/windows/hardware/input-devices/change-mouse-settings


自動適用を希望された場合は、現在の配役・ファイルパスを記録し、現在のテーマを別名で保存できる場合は保存する。ユーザーに適用先と変更する役割を示して明確な承認を取る。元に戻せるようにし、生成対象の12種類から指定された役割だけ変更する。その他のWindowsポインターは変更しない。可能ならWindows標準の設定UIで操作する。変更手段がない環境はマニュアル設定方法だけ案内し、成功を推測しない。
