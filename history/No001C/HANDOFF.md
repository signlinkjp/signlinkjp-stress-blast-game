# 次の開発担当者へ — No.001-C

## 到達点を先に確認

本版は「映画級完成版」ではない。`STATUS.md`を必ず読む。Android APKの生成・署名検証に成功したが、Android端末で起動したという証拠はない。iOSは未ビルド。WebのGPUシェーダーはSwiftShaderで実際に動作し、描画画像を保存した。ソフトウェアGPUの120フレーム計測は中央値50ms、平均約20.28fps。60fps達成とは報告しない。値の再測定は`tools/benchmark_C.py`。

## 原本と保存構造

入力：`cosmic_release_No001B_source.zip`（Library由来のNo.001-B）。原本は変更していない。既存左右GLBは写真テクスチャ・骨格なしのプロジェクト生成モデルだった。CではArtecスキャン由来モデルへ表示を置換。旧モデルもassetsに残す。

| パス | 用途 |
|---|---|
| src/index.template.html | 画面、状態管理、入力、音の基礎、Canvas効果、手のGPU描画コード |
| src/renderer.js | WebGL球面描画、テクスチャ、HDR、ブルーム、トーンマップ、歪み、コンテキスト復旧 |
| src/hand-shader.glsl | 実スキャンに適用する手続き皮膚／GGXシェーダー |
| src/audio-extra.js | HRTF・距離減衰・残響・WAVデコード／再生 |
| tools/prepare_C_assets.py | 16画像中の使用画像からアトラス等を生成、PLYから左右GLBと埋め込みメッシュ生成 |
| tools/earth_sphere.py | 地球上空用の球体画像を実地球マップから描画 |
| tools/build.py | テンプレート＋素材からindex.html生成、両ネイティブHTML更新 |
| native/ios | SwiftUI/WKWebView/Core Haptics + XcodeGen |
| native/android | WebView/VibrationEffect + Gradle設定 + SDK直接ビルド手順 |
| dist | 実際に生成した開発用署名APK |
| evidence | テスト、ビルド、ベンチ、実描画PNG、同一性ハッシュ |
| licenses | 全取得素材の出典・改変・SHA-256・取得失敗記録 |

## 必ず維持する契約

`MAX=20000`、`FIRE=3000`。破壊換算数＝ミリ秒×100000を四捨五入。地球は`earth:true`であり、`fire`の破壊時刻設定、render中のburst、finish中のdead処理のすべてで除外する。

`phase`: idle → charge → fire → result → charge ...。ホーム、中断、取消でresetChargeし、発射完了タイマー・充填タイマー・音源・振動を止める。低FPSでも結果の論理確定を3秒で行うため、`resultDeadline`のタイマーを削除しない。バックグラウンドでは中断する。

経過秒はUIに表示しない。最大20秒という操作説明は表示している。音・振動・控えめ演出は設定でOFFできる。正式名称・アイコンを勝手に確定しない。

## 描画の正確な範囲

惑星は実テクスチャを球面投影する平面インポスターで、地殻は物理分割していない。手は実スキャンの三角形メッシュだが、GLBを実行時に読み込むローダーではなく、同じ形状をビルド時に変換して埋め込む。5万三角形、25002頂点、固定姿勢。左手は鏡像。

シーンは16-bit half-float FBOを試し、不成立時にRGBA8へ降格。低解像度の2段階ブルームとACES。ビーム散乱は解析的円錐＋2Dノイズ密度サンプル。Canvasに手のGPU描画結果と粒子／電撃を合成するため、全要素が単一HDRシーンで照明されるわけではない。写真皮膚／爪素材、骨格、立体破片、3D銀河空間は今後の実装。

## 再現環境

今回：Linux、Python 3.12、Node、Pillow/NumPy、trimesh 5.2.5、fast-simplification、FFmpeg、Python Playwright。通常Chromeはprocess singletonソケット制約で起動失敗。公式Chrome for Testing **131.0.6778.204 headless-shell**では成功。ブラウザーは同梱しない。`CHROMIUM`を実際のブラウザーバイナリへ指定。

```sh
python tools/prepare_C_assets.py
python tools/earth_sphere.py
python tools/build.py
CHROMIUM=/path/to/chrome-headless-shell python test_B.py
CHROMIUM=/path/to/chrome-headless-shell python test_additions.py
CHROMIUM=/path/to/chrome-headless-shell python test_C.py
CHROMIUM=/path/to/chrome-headless-shell python tools/capture_C.py
CHROMIUM=/path/to/chrome-headless-shell python tools/benchmark_C.py
```

Canvas向け手画像はGPUレンダーの実出力`assets/hand_scan_fallback.png`。形状／シェーダーを変えた場合は`test_C.py`が書く`evidence/C_hand_gpu.png`をここへコピーしてからHTMLを再ビルドする。旧`tools/upgrade.py`はA→Bの履歴ツールで、Cへ再適用しない。

## Androidの実ビルド

公式Android SDK platform 35 + build-tools 35.0.0を利用。環境にjavacがなかったため、Maven CentralのEclipse ECJ **3.40.0**を使いJavaコンパイルし、SDKのD8・aapt2・zipalign・apksignerでAPKを生成。ログにv2/v3署名検証成功あり。JDKのjavacがある環境ならECJは不要。

```sh
python native/android/build_direct.py --sdk /path/android-sdk
# または、JREのみの場合:
python native/android/build_direct.py --sdk /path/android-sdk --ecj /path/ecj-3.40.0.jar
```

標準配置は`platforms/android-35`と`build-tools/35.0.0`。`--tools`で実際のbuild-toolsディレクトリを指定可能。今回のSDK ZIP展開先フォルダ名はandroid-15だったが、source.propertiesのPkg.Revisionは35.0.0。

出力は`native/android/build-direct/Cosmic-No001C-debug.apk`。`dist`内の配布コピーとハッシュが一致すること。開発用キーストアはパッケージに含めない。再生成した鍵で既存APKへ更新インストールできない場合は、テスト端末で旧デバッグ版を削除して入れ直す。製品用署名を流用／捏造しない。Gradle経路は未実行。

## iOSの次の一歩

macOS/XcodeとXcodeGenが必要。プロジェクト生成後、まずシミュレーターの無署名ビルド、次にユーザーの正式署名環境で実機確認する。

```sh
cd native/ios
xcodegen generate
xcodebuild -project CosmicRelease.xcodeproj -scheme CosmicRelease -sdk iphonesimulator -configuration Debug -derivedDataPath build CODE_SIGNING_ALLOWED=NO build
```

本コマンドはこの環境では実行していない。Core Hapticsは実機が必要。Bundle ID、チーム、正式アプリ名、アイコン、配布設定は未確定。TestFlight完了とは報告しない。

## 素材ライセンスの注意

Artecの現WebページはCC BY 4.0リンクだが、取得ZIP内はCC BY 3.0。ZIP内原文を保持し、3.0に従ったクレジットを入れている。Solar System ScopeはCC BY 4.0。KenneyはCC0。素材の改変とミラー化を明記済み。元からあるB資産に明示的なライセンスファイルはなかったため、勝手にCC0へ変えない。

## 次工程の受入条件

- 実機で音が出る、左右の定位が聞き取れる、音OFF／振動OFFが効く。
- 20秒長押し、タップ、20回連続、マルチタッチ、ホーム復帰、中断、回転で固まらない。
- すべての経路で地球破壊ゼロ。結果は3秒以内に論理確定。
- iOS/Androidそれぞれ実ビルド・実起動のログを残す。
- 端末名、OS、解像度、平均／p95フレーム時間、メモリ、10分後の熱状態を記録する。
- 新素材は実ファイルの寸法・形式・権利を検査。検索結果やダウンロード試行だけで「取得済み」と数えない。
