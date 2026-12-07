package com.atriaone.syncpreview;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.graphics.Color;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.util.*;
import android.util.Base64;

public final class MainActivity extends Activity {
  private static final String HOST="appassets.androidplatform.net";
  private WebView web;
  private ModelHost modelHost;
  private ValueCallback<Uri[]> upload;
  private byte[] pendingExport;
  private WebUpdates updates;
  private boolean checking=false;
  private long lastCheck=0;
  private String updateStatus="Checking approved updates…";
  private final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
  private final Runnable periodic=new Runnable(){public void run(){checkUpdates(false);handler.postDelayed(this,30*60*1000);}};
  private static boolean local(Uri u){return "https".equals(u.getScheme())&&HOST.equals(u.getHost())&&u.getPort()==-1;}
  private WebResourceResponse reject(){return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(new byte[0]));}
  @Override public void onCreate(Bundle state){
    super.onCreate(state);
    getWindow().setStatusBarColor(Color.rgb(12,21,22));getWindow().setNavigationBarColor(Color.rgb(12,21,22));
    try(InputStream key=getAssets().open("update-public.der")){updates=new WebUpdates(new File(getFilesDir(),"atria-signed-web"),p->getAssets().open("site/"+p),new WebUpdates.Remote(),WebUpdates.read(key,8192));}catch(Exception e){updateStatus="Signed update channel not configured. Bundled tools still work offline.";}
    web=new WebView(this);web.setBackgroundColor(Color.rgb(12,21,22));setContentView(web);
    WebView.setWebContentsDebuggingEnabled(false);
    WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);
    s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    s.setJavaScriptCanOpenWindowsAutomatically(false);s.setSupportMultipleWindows(false);s.setSafeBrowsingEnabled(true);
    CookieManager.getInstance().setAcceptCookie(false);
    web.addJavascriptInterface(new ExportBridge(),"AtriaAndroid");
    modelHost=new ModelHost(this);web.addJavascriptInterface(modelHost,"AtriaNativeModel");
    web.setWebViewClient(new WebViewClient(){
      @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){
        Uri u=req.getUrl();if(local(u))return false;
        if(req.isForMainFrame()&&req.hasGesture()&&"https".equals(u.getScheme()))try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception ignored){}
        return true;
      }
      @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest req){
        Uri u=req.getUrl();if(!local(u)||!"GET".equals(req.getMethod()))return reject();
        String p=u.getPath();if(p==null)return reject();p=p.replaceFirst("^/","");if(p.isEmpty())p="index.html";
        if(!p.matches("[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")||p.contains(".."))return reject();
        try{
          String type=p.endsWith(".html")?"text/html":p.endsWith(".js")?"application/javascript":p.endsWith(".css")?"text/css":p.endsWith(".json")||p.endsWith(".webmanifest")?"application/json":p.endsWith(".svg")?"image/svg+xml":p.endsWith(".png")?"image/png":"application/octet-stream";
          Map<String,String> headers=new HashMap<>();headers.put("X-Content-Type-Options","nosniff");headers.put("Cache-Control","no-store");
          return new WebResourceResponse(type,"UTF-8",200,"OK",headers,updates==null?getAssets().open("site/"+p):updates.open(p));
        }catch(IOException e){return reject();}
      }
      @Override public void onPageFinished(WebView v,String url){super.onPageFinished(v,url);if(url.equals("https://"+HOST+"/index.html"))showUpdateStatus();}
      @Override public void onReceivedSslError(WebView v,SslErrorHandler h,android.net.http.SslError e){h.cancel();}
    });
    web.setWebChromeClient(new WebChromeClient(){
      @Override public boolean onShowFileChooser(WebView w,ValueCallback<Uri[]> cb,FileChooserParams p){
        if(upload!=null)upload.onReceiveValue(null);upload=cb;
        Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("*/*");
        i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,p.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE);
        ArrayList<String> mime=new ArrayList<>();for(String t:p.getAcceptTypes())if(t!=null&&t.contains("/")&&!t.contains(","))mime.add(t);
        if(!mime.isEmpty())i.putExtra(Intent.EXTRA_MIME_TYPES,mime.toArray(new String[0]));
        try{startActivityForResult(i,101);}catch(Exception e){upload=null;cb.onReceiveValue(null);}return true;
      }
    });
    web.loadUrl("https://"+HOST+"/index.html");
  }
  private void showUpdateStatus(){if(web!=null)web.evaluateJavascript("window.atriaNativeStatus&&window.atriaNativeStatus("+org.json.JSONObject.quote(updateStatus)+","+(updates!=null&&updates.pending())+")",null);}
  private void checkUpdates(boolean manual){if(updates==null){showUpdateStatus();return;}if(checking||web==null)return;long now=android.os.SystemClock.elapsedRealtime();if(!manual&&lastCheck!=0&&now-lastCheck<60000){showUpdateStatus();return;}checking=true;lastCheck=now;updateStatus="Checking approved updates…";showUpdateStatus();new Thread(()->{String status;try{boolean changed=updates.check();status=(changed||updates.pending())?"Approved update "+updates.version()+" downloaded. Knowledge refreshed; save work and load the new version.":"Up to date · "+updates.version();}catch(Exception e){status="No update applied. Existing tools and knowledge are safe offline.";}final String next=status;runOnUiThread(()->{checking=false;updateStatus=next;showUpdateStatus();});},"atria-update").start();}
  @Override protected void onResume(){super.onResume();handler.removeCallbacks(periodic);checkUpdates(false);handler.postDelayed(periodic,30*60*1000);}
  @Override protected void onPause(){handler.removeCallbacks(periodic);super.onPause();}
  public final class ExportBridge {
    @JavascriptInterface public void checkUpdates(){runOnUiThread(()->MainActivity.this.checkUpdates(true));}
    @JavascriptInterface public void applyUpdate(){runOnUiThread(()->{if(web!=null&&updates!=null&&updates.pending()){updates.activate();updateStatus="Updated · "+updates.version();web.loadUrl("https://"+HOST+"/index.html");}});}
    @JavascriptInterface public void save(String name,String mime,String data){
      if(name==null||mime==null||data==null||data.length()>46_000_000)return;
      final String safe=name.replaceAll("[^A-Za-z0-9._ -]","_").replaceFirst("^\\.+","");
      final String type=mime.matches("(text/(plain|csv)|application/(json|octet-stream)|image/(png|jpeg|webp))")?mime:"application/octet-stream";
      runOnUiThread(()->{
        if(pendingExport!=null){Toast.makeText(MainActivity.this,"Finish the current export first.",Toast.LENGTH_SHORT).show();return;}
        try{pendingExport=Base64.decode(data,Base64.DEFAULT);if(pendingExport.length>33554432)throw new IOException();
          Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType(type);i.putExtra(Intent.EXTRA_TITLE,safe.isEmpty()?"atria-export":safe.substring(0,Math.min(120,safe.length())));startActivityForResult(i,102);
        }catch(Exception e){pendingExport=null;Toast.makeText(MainActivity.this,"Export unavailable.",Toast.LENGTH_LONG).show();}
      });
    }
  }
  @Override protected void onActivityResult(int request,int result,Intent data){
    super.onActivityResult(request,result,data);
    if(request==ModelHost.PICK_MODEL){if(result==RESULT_OK&&data!=null&&data.getData()!=null&&modelHost!=null)modelHost.importUri(data.getData());}
    else if(request==101){ValueCallback<Uri[]> cb=upload;upload=null;if(cb==null)return;ArrayList<Uri> items=new ArrayList<>();
      if(result==RESULT_OK&&data!=null){if(data.getClipData()!=null){for(int i=0;i<Math.min(20,data.getClipData().getItemCount());i++){Uri u=data.getClipData().getItemAt(i).getUri();if(u!=null&&"content".equals(u.getScheme()))items.add(u);}}else if(data.getData()!=null&&"content".equals(data.getData().getScheme()))items.add(data.getData());}
      cb.onReceiveValue(items.isEmpty()?null:items.toArray(new Uri[0]));
    }else if(request==102){byte[] bytes=pendingExport;pendingExport=null;if(result==RESULT_OK&&data!=null&&data.getData()!=null&&bytes!=null){try(OutputStream out=getContentResolver().openOutputStream(data.getData(),"w")){if(out==null)throw new IOException();out.write(bytes);Toast.makeText(this,"Export saved.",Toast.LENGTH_SHORT).show();}catch(Exception e){Toast.makeText(this,"Could not save export.",Toast.LENGTH_LONG).show();}}}
  }
  @Override public void onBackPressed(){if(web!=null)web.evaluateJavascript("(()=>{if(typeof active!=='undefined'&&active!=='launch'){show('launch');return true}return false})()",v->{if(!"true".equals(v))finish();});else super.onBackPressed();}
  @Override protected void onDestroy(){if(upload!=null){upload.onReceiveValue(null);upload=null;}pendingExport=null;if(modelHost!=null)modelHost.close();if(web!=null){web.removeJavascriptInterface("AtriaNativeModel");web.removeJavascriptInterface("AtriaAndroid");web.destroy();web=null;}handler.removeCallbacks(periodic);super.onDestroy();}
}