# No.001-C — 宇宙ストレス発散アプリ（正式名称・アイコン未決定）

No.001-Bからの開発継続版。**実装・WebGL実描画・Web回帰検証・AndroidデバッグAPK生成まで実施。映画級の完成、スマホ実機60fps、iOSビルド完了を意味しません。**

## 最初に開くもの

- `index.html`：画像・3D形状・音源を埋め込んだオフライン実行版。ブラウザーで開く。iPhoneのファイルプレビューはアプリ実行環境ではないため、SafariでHTTP(S)配信するか、下記iOSプロジェクトをビルドする。
- `HANDOFF.md`：次の担当者向けの再現手順・設計・残件。
- `STATUS.md`：今回の達成範囲と未完了。
- `evidence/`：実際のアプリ描画PNG、テストログ、ビルドログ。生成AIで作ったイメージ画像ではない。
- `dist/Cosmic-No001C-debug.apk`：開発用署名のAndroid APK。実端末インストール・実機振動は未確認。Play配布用署名ではない。
- `licenses/ATTRIBUTION.md` / `asset-manifest.json`：出典、ライセンス、改変、寸法、SHA-256。

## 今回の変更

1. Solar System Scopeの宇宙画像16点を実取得。14点は横4096px以上、うち10点は横8192px（リング含む）。実行時はメモリを抑えた派生テクスチャを使用。実データ由来の地球昼・夜・雲、惑星表面、銀河を反映。
2. Artec 3Dの実物手スキャンを取得。80万→5万三角形へ軽量化し、左右GLBを生成。左は同じスキャンの反転派生。皮膚の写真テクスチャ・骨格はなく、皮膚色・微細模様・反射はシェーダーによる補完。指先に充填・ビーム起点を合わせた。
3. 球面テクスチャ、GGX反射モデル、HDR対応中間バッファ、ブルーム、ACESトーンマッピング、空間歪み、ビームの散乱光近似を追加。半精度HDRが使えない機器はRGBA8へ降格。WebGL非対応時はCanvasへ。
4. Kenney Sci-Fi Soundsの73 OGGを取得。3音をWAV化して正式使用。既存合成音と重ね、HRTF・距離減衰・小さな残響へ接続。停止時のノード切断も追加。
5. 3秒完了を描画フレームに依存しないタイマーに修正。GPUコンテキスト復旧、描画範囲外の惑星省略、可変描画解像度を実装。
6. iOS Core Hapticsリセット対応、Androidシステムバー余白・休止復帰処理を追加。両OS同梱HTMLとAPK内HTMLのバイト一致を検査。

## 維持した操作

長押し開始→離して発射。最大20秒で自動発射。経過秒は表示しない。破壊換算数は `round(clamp(milliseconds, 0, 20000) × 100000)`、上限20億。49個の可視ターゲット＋背景星でスケール感を演出し、20億個の実オブジェクトを生成するわけではない。地球は破壊予定・破片生成・完了処理の対象外。

左右の手、宇宙空間／地球上空、効果音、振動、控えめな光・揺れ、連続プレイを維持。スコアは演出の換算値で、心理・医学的測定ではない。ホームへ戻る、ポインター取消、アプリ中断で安全に停止する。

## 検証の読み方

`test_C.py`の36チェックを通過。B由来の回帰テストも実行。WebGLシェーダー・HDR・描画確認はChromium 131 Headless Shell / SwiftShader上。物理GPU・iPhone・Android実機の検証ではない。`software-benchmark.json`はソフトウェアGPUの参考値であり、実機60fpsの証拠にはしない。

Android API 35でJava→DEX→APK→開発署名まで実施し、v2/v3署名を検証。Gradleビルドではなく、公式SDKツールを直接使ったビルド。iOSはSwiftUI/WKWebViewのソースとXcodeGen定義まで。macOS/Xcodeがないため、iOSのコンパイル、署名、TestFlightは未実施。

## 実行・再ビルド

```sh
python -m http.server 8000
# http://localhost:8000/index.html
```

ビルド済みHTMLは依存ライブラリなし。開発用の再生成にはPython・Pillow・NumPy・trimesh・fast-simplification・FFmpegが必要。

```sh
python tools/prepare_C_assets.py
python tools/earth_sphere.py
python tools/build.py
# test用: pip install playwright && playwright install chromium
CHROMIUM=/path/to/chromium python test_B.py
CHROMIUM=/path/to/chromium python test_additions.py
CHROMIUM=/path/to/chromium python test_C.py
```

`src/index.template.html`、`src/renderer.js`、`src/hand-shader.glsl`、`src/audio-extra.js`を編集し、`tools/build.py`で埋め込みHTMLとネイティブ資産を更新する。埋め込み済みHTMLを直接修正しない。

第三者素材のクレジットは設定画面にも入っている。配布時に削除しない。詳細な未完了項目はSTATUS.mdを参照。
