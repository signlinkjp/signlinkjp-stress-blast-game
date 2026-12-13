# No.001-D2 引き継ぎ
`python tools/prepare_D2_assets.py`（numpy/Pillow/trimesh）で既存スキャンの静的ポーズと4K星雲合成を再生成。`python tools/build.py`（ffmpeg）でHTML生成、両OS同期。`python test_D2_regression.py`、`python test_D2_layout.py`、`xvfb-run -a python test_D2_gpu.py`。旧版資料はhistory参照。
次は実写の甲側手指・爪・PBR素材と骨格、深度付き全演出の統合、実写宇宙素材、剛体破片、3D電撃・体積光、実機性能（16.7ms）、音響/触覚遅延、Android SDK35/Xcode Build6を検証。現行の手首下端・手縮小・宇宙主役の構図を維持する。ゲーム仕様は変更しない。名称とアイコンは未決定。公式配布は未実施。
