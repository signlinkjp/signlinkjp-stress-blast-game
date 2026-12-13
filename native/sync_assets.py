from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
for p in ['native/ios/StressBlast/index.html','native/android/app/src/main/assets/index.html']:
    shutil.copyfile(root/'index.html',root/p)
