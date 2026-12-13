"""Reproducible SDK-only debug APK build. Requires SDK 35 build-tools/platform, JDK.
Usage: python build_direct.py --sdk /path/android-sdk [--tools /path/build-tools/35.0.0]
No signing secrets are embedded. Generates a local development-only keystore.
"""
from pathlib import Path
import subprocess,os,argparse,zipfile,shutil,xml.etree.ElementTree as ET
p=argparse.ArgumentParser();p.add_argument('--sdk',required=True);p.add_argument('--tools');p.add_argument('--ecj');a=p.parse_args()
R=Path(__file__).resolve().parent;S=Path(a.sdk);T=Path(a.tools) if a.tools else S/'build-tools/35.0.0';J=S/'platforms/android-35/android.jar'
if not J.exists():J=S/'android-35/android.jar'
B=R/'build-direct';B.mkdir(exist_ok=True);(B/'classes').mkdir(exist_ok=True);(B/'dex').mkdir(exist_ok=True)
def run(args):
 print('RUN',args[0],flush=True);subprocess.run([str(x) for x in args],check=True)
for n in ['aapt2','zipalign']:os.chmod(T/n,0o755)
ns='http://schemas.android.com/apk/res/android';ET.register_namespace('android',ns)
root=ET.parse(R/'app/src/main/AndroidManifest.xml').getroot();root.set('package','jp.signlink.stressblast');root.set('{'+ns+'}versionCode','1');root.set('{'+ns+'}versionName','1.0.0');root.find('application/activity').set('{'+ns+'}name','jp.signlink.stressblast.MainActivity')
root.find('application').set('{'+ns+'}debuggable','true')
uses=ET.Element('uses-sdk',{'{'+ns+'}minSdkVersion':'26','{'+ns+'}targetSdkVersion':'35'});root.insert(0,uses);ET.ElementTree(root).write(B/'AndroidManifest.xml',encoding='utf-8',xml_declaration=True)
compiler=['java','-jar',a.ecj,'-8'] if a.ecj else ['javac','-source','8','-target','8']
run(compiler+['-classpath',J,'-d',B/'classes',R/'app/src/main/java/jp/signlink/stressblast/MainActivity.java'])
run(['java','-cp',T/'lib/d8.jar','com.android.tools.r8.D8','--lib',J,'--min-api','26','--output',B/'dex',*sorted((B/'classes').rglob('*.class'))])
run([T/'aapt2','link','-I',J,'--manifest',B/'AndroidManifest.xml','-A',R/'app/src/main/assets','-o',B/'unsigned.apk'])
with zipfile.ZipFile(B/'unsigned.apk','a',compression=zipfile.ZIP_DEFLATED) as z:
 for f in (B/'dex').glob('*.dex'):z.write(f,f.name)
run([T/'zipalign','-f','4',B/'unsigned.apk',B/'aligned.apk'])
key=B/'development-only.keystore'
if not key.exists():run(['keytool','-genkeypair','-keystore',key,'-storepass','android','-keypass','android','-alias','androiddebugkey','-dname','CN=STRESS BLAST Development,O=Local Test,C=JP','-keyalg','RSA','-keysize','2048','-validity','365'])
run(['java','-jar',T/'lib/apksigner.jar','sign','--ks',key,'--ks-pass','pass:android','--key-pass','pass:android','--out',B/'StressBlast-debug.apk',B/'aligned.apk'])
run(['java','-jar',T/'lib/apksigner.jar','verify','--verbose',B/'StressBlast-debug.apk'])
print('Built debug APK (not release signed):',B/'StressBlast-debug.apk')
