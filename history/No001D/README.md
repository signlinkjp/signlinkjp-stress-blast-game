# Cosmic Release — No.001-D 開発継続版（正式名称・アイコン未定）

No.001-Cの完全回収ZIPを基点とする追加実装。映画級完成版ではありません。

- `index.html`：埋め込み素材付きオフラインHTML。SafariなどでHTTP(S)配信、またはWebViewから起動。iOSファイルプレビューだけでは動かない場合があります。
- `src/planet-mesh.js`：球体の地殻区画（32/128区画）と内壁、リングの3Dジオメトリ。
- `src/renderer.js`：深度バッファ、距離投影、3D破片の回転・拡散、3D星粒子、8サンプル光密度積分、既存HDR・ブルーム。
- `src/hand-shader.glsl`：実物スキャンの手続き皮膚色、粗さ、微細な皮膚模様。写真皮膚、爪の専用材質、指の骨格は未完成。
- `src/index.template.html`：操作、9音源、共通7キュー、Canvas実画像テクスチャ、最適化。
- `tools/build.py`：オフラインHTML再生成、両OSの同梱HTML同期。
- `test_D.py`：今回の独立テスト。`evidence/test_D_results.json`で実施範囲確認。
- `native/`：両OSのWebViewアプリ外殻とネイティブ振動。0.1.2 Build 4設定。Dのバイナリは未生成。
- `history/No001C/`：Cのレポート・画像・APK。Dの動作証拠として使用しない。
- `licenses/`：取得済みの素材・原本・出典を維持。Dで追加した音源の派生元とハッシュも記録。

## 再現
Python、FFmpeg、Playwright、Chromiumを準備。`python tools/build.py`、`python test_D.py`。GL有効環境では実際のWebGL画面を追加検証すること。Android SDK 35環境で `python native/android/build_direct.py --sdk <SDK>`、iOSはmacOS・XcodeGenで `native/ios/project.yml` から生成しビルドする。署名・配布は別途。

最大20秒、経過秒非表示、3秒完了、換算上限20億、地球保護、左右/地球上空/宇宙、連続プレイを維持。
