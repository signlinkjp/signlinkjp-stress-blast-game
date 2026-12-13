# No.001-B — Cosmic release (仮称)
## 実行
`index.html` は自己完結したオフライン試作。Safari/Chromeで開くか、`python -m http.server 8000` で配信。iOSファイルプレビューでJavaScriptが動かない場合はSafariでHTTP(S)配信版を開く。正式名称/アイコンは未決定。既存の長押し、20秒上限、3秒の破壊、地球保護、左右の手、連続プレイ、設定を維持。破壊数は演出用換算で心理測定ではない。

## B実装
- 自作の左右GLB。スキンと爪の2メッシュ、各64,044三角形、閉じたメッシュ。骨格/スキニング/実写スキャンは未実装。WebGLでは頂点/法線から照明を計算、Canvas時は同じ形状の事前レンダリング。手の位置と指先光線起点を連動。モデルは固定姿勢。
- 1536×1024の自作星雲、1024×1024の架空地球風球体画像。地形は実データではない。49個の惑星・地球1個・680背景星を表示。GPU惑星は球体インポスターと手続き型シェーダー。Canvasにも代替描画。
- 発光する亀裂（WebGL）、岩片、粒子、二重衝撃波、広がるビーム、充填エネルギーの回転リング。上限1900粒子（旧粒子追加時に1500へ間引き）。発射後3秒以内に論理上の破壊完了。バックグラウンド時の中断を処理。
- Web Audioによる生成音、重低音、左右定位、コンプレッサー、ノイズ再利用。実録音源/空間HRTF/実機音圧は未検証。振動は設定OFF可能、充填段階・発射・停止のネイティブブリッジを追加。
- 描画ピクセル予算、GPU手の照明キャッシュ、粒子上限、低刺激設定。60fpsは目標であり保証しない。`CosmicMetrics()` は直近のフレーム間隔を取得。

## ネイティブ（WebViewベースの試作外殻）
`python native/sync_assets.py` で各OSにHTMLを同期済み。
- iOS: macOS上でXcodeとXcodeGenを導入し、`cd native/ios && xcodegen generate`。生成した `.xcodeproj` をXcodeで開き、開発チーム・Bundle IDを設定して実機ビルド。Core Haptics、非対応時のUIKitフォールバック、アプリ中断時停止。Swift構文解析のみ実施、SDK型検査・署名・端末検証未実施。
- Android: Android Studioで `native/android` を開き、SDK 35、JDK 17、対応Gradleを用意して同期・実機ビルド。VibrationEffectとAndroid 12以降のVibratorManager。SDK/Gradle未導入のためビルド未実施。ラッパーは同梱HTMLと振動APIを使うもので、Metal/Vulkan専用エンジンへの移植ではない。
- 配布/TestFlight/Play内部テストは未実施。署名設定/正式アプリ名/アイコン未設定。

## 素材調査（未取得）
- https://www.solarsystemscope.com/textures/ — NASA等のデータを加工したCC BY 4.0素材。利用時は各素材のライセンス確認、クレジットと改変明示。
- https://maps.jpl.nasa.gov/tmaps/ — NASA/JPL惑星画像候補。各素材の利用条件を確認。
- https://mint.gg/free-3d-models/pointing-hand — CC0指差し手モデル候補。ライセンス確認、トポロジー、姿勢、PBR確認を取得後実施。
- https://www.innerscene.com/tools/library/3d-parts/posable-anatomical-right-hand-f6098b4f — CC0骨格手モデル候補。
外部ダウンロードはDNS/取得エラーで失敗。上記素材は未同梱。自作の暫定素材は `assets/` に収録。

## 検証
`python test_B.py` / `python test_additions.py`（Playwright/Chromium）。テスト記録同梱。実行環境ではWebGLコンテキストが作成不可。GPUシェーダー/3DメッシュのGPU実描画は未検証。Linux Swift構文解析のみ。実機60fps/音響/触覚の測定は次工程。生成素材は `python tools/generate_assets.py`（numpy/scipy/skimage/trimesh/Pillow）で再生成可能。`tools/upgrade.py` はA→Bの開発履歴用で、最終HTMLに再適用しないこと。
