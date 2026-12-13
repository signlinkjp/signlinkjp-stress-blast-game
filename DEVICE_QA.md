# STRESS BLAST!! 実機検証手順（性能は D5 のまま・未実施）

本工程で新規 APK/IPA は生成していない。実行する端末・署名・SDK が必要。

1. Android: JDK/SDK 35/Gradle環境で `cd native/android && gradle :app:assembleDebug`。`adb install -r app/build/outputs/apk/debug/app-debug.apk`。iOS: macOS + Xcode + XcodeGen で `cd native/ios && xcodegen generate`、開発用署名でビルドし実機に導入。正式配布不要。
2. 同じ端末・同じ表示設定・音量・バイブ・温度・画面向き・充填時間で **D4とD5を交互に** 計測する（順序の偏りを避ける）。デバッグビルドの `CosmicMetrics()` (same object as `StressBlastMetrics()`) で、GPU属性、フレーム時間、`gpu.qualityScale`、`gpu.passes`、`gpu.textureBytes`、`gpu.handBakes` を取得する。
3. D5の見るべき点:
   - 起動直後〜10秒で `qualityScale` が何に収束するか（D5は8フレームごとに判断し、リサイズ後14〜24フレームは待つ）。実GPUなら1.0に張り付くはず。
   - 通常時60fps（16.7ms）と P95/P99 が16.7〜20msに収まるか。発射3秒間のコマ落ちがD4より短いか。
   - 手の再ベイク（`gpu.handBakes`）が増えないこと。増えるのは画面サイズ・DPI段階・左右の手の変更時だけ。画面回転を繰り返すと1回ずつ増えるのが正常。
   - `gpu.textureBytes` が20MiB、`targetBytes` が約3.6MBであること（D4は68MiB／6.25MB）。
4. シナリオ: ウォームアップ後、通常10秒、10秒充填→発射3秒を10回、20秒自動発射、縦横、左手/右手、地球上空/宇宙、バックグラウンド復帰、音/バイブOFF、低刺激。連続20分試験で熱・電池・メモリ増加・フレーム遅延を記録。端末温度やバッテリーを無理に上げない。
5. AndroidはPerfetto/Android Studio Profiler、iOSはInstruments（Core Animation / Metal / Memory）で測定。WebViewのrAFとOS合成フレームは別指標として扱う。`adb shell dumpsys meminfo jp.signlink.stressblast` でプロセスメモリを記録できる。
6. 合格目安（実績ではない）: 通常時60fps維持（16.7ms）、P95が20ms以下、発射時も30fps以上、熱・電力の異常なし、地球保護・49破壊・20秒/3秒の期限、入力遅延・音途切れ・振動同期に問題なし。**解像度を大きく落としてFPSを稼いだ扱いにしない**（D5は動的解像度で0.78前後、D4は0.70で運用していた）。
7. 手の見た目は実機で必ず目視する: 指先の陰影、爪、エネルギー発光のグラデーション、発射時のリコイル。D5は手を「同じ50,000三角形メッシュから一度だけ焼いたテクスチャ」で合成するため、DPI段階が変わった直後の1フレームだけ再ベイクが走る。
