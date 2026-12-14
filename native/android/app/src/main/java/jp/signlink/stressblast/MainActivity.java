package jp.signlink.stressblast;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.Build;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.VibratorManager;
import android.webkit.*;
import android.view.WindowInsets;
import android.graphics.Insets;
import org.json.JSONArray;

public final class MainActivity extends Activity {
  private WebView web; private Vibrator vib;
  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    vib=Build.VERSION.SDK_INT>=31?getSystemService(VibratorManager.class).getDefaultVibrator():getSystemService(Vibrator.class);
    web=new WebView(this);
    if(Build.VERSION.SDK_INT>=30){web.setOnApplyWindowInsetsListener((v,insets)->{Insets bars=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());v.setPadding(bars.left,bars.top,bars.right,bars.bottom);return insets;});} web.setBackgroundColor(0xff050713); setContentView(web);
    WebSettings s=web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowContentAccess(false); s.setAllowFileAccess(false); s.setBlockNetworkLoads(true); s.setMediaPlaybackRequiresUserGesture(false);
    web.addJavascriptInterface(new Object(){@JavascriptInterface public void pulse(String json){runOnUiThread(()->play(json));}},"StressBlastHaptics");
    web.setWebViewClient(new WebViewClient(){
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r){
        String url=r.getUrl().toString();
        if("file:///android_asset/index.html".equals(url))return false;
        // The game is offline; the privacy policy's contact link opens the mail app.
        if(url.startsWith("mailto:")||url.startsWith("tel:")){
          try{Intent i=new Intent(Intent.ACTION_VIEW,Uri.parse(url));i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);startActivity(i);}catch(Exception ignored){}
        }
        return true;
      }});
    web.loadUrl("file:///android_asset/index.html");
  }
  private void play(String json){
    try { if(vib==null||!vib.hasVibrator())return; JSONArray arr=new JSONArray(json); if(arr.length()>16)return; if(arr.length()==0){vib.cancel();return;}
      long[] timing=new long[arr.length()+1]; int[] amp=new int[timing.length]; long total=0;
      for(int i=0;i<arr.length();i++){long n=Math.max(0,Math.min(1000,arr.getLong(i))); total+=n; timing[i+1]=n; amp[i+1]=(i%2==0&&n>0)?(int)Math.min(245,65+n*2):0;}
      if(total>3000)return; vib.cancel(); if(total==0)return;
      vib.vibrate(vib.hasAmplitudeControl()?VibrationEffect.createWaveform(timing,amp,-1):VibrationEffect.createWaveform(timing,-1));
    } catch(Exception ignored){}
  }
  @Override protected void onPause(){if(vib!=null)vib.cancel(); if(web!=null){web.evaluateJavascript("window.dispatchEvent(new Event('blur'))",null);web.onPause();web.pauseTimers();}super.onPause();}
  @Override protected void onResume(){super.onResume(); if(web!=null){web.onResume();web.resumeTimers();}}
  @Override protected void onDestroy(){if(vib!=null)vib.cancel();if(web!=null){web.removeJavascriptInterface("StressBlastHaptics");web.destroy();}super.onDestroy();}
}
