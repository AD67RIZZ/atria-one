from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(file, old, new):
    p=root/file
    s=p.read_text()
    if s.count(old)!=1: raise RuntimeError(f"Expected one match in {file}: {old[:100]}; got {s.count(old)}")
    p.write_text(s.replace(old,new,1))
k="android/src/com/atriaone/preview/ModelHost.kt"
edit(k,'@JavascriptInterface fun state(): String =','@Volatile private var downloadStatus = ""\n    @JavascriptInterface fun state(): String =')
edit(k,'.put("downloadActive",downloading.isNotEmpty())','.put("downloadStatus",downloadStatus).put("downloadActive",downloading.isNotEmpty())')
edit(k,'@JavascriptInterface fun downloadRecommended(){val choice=recommended(); if(choice=="NONE"){activity.runOnUiThread{AlertDialog.Builder(activity).setTitle("Not enough free resources").setMessage("Free memory and storage, then try again. You can also choose a model manually in AI settings.").setPositiveButton("OK",null).show()};return}; offerDownload(choice)}','''@JavascriptInterface fun downloadRecommended(){
        val choice=recommended()
        if(choice!="NONE"){offerDownload(choice);return}
        activity.runOnUiThread {
            if(closed || activity.isFinishing || activity.isDestroyed)return@runOnUiThread
            downloadStatus="No automatic recommendation. Choose a model or free resources."
            AlertDialog.Builder(activity).setTitle("Choose an AI model")
                .setMessage("Available memory is below the automatic recommendation. You can still download a model if you have enough storage. Running it may require more free memory.")
                .setNegativeButton("Cancel",null)
                .setNeutralButton("E2B (2.59 GB)"){_,_->offerDownload("E2B")}
                .setPositiveButton("E4B (3.66 GB)"){_,_->offerDownload("E4B")}.show()
        }
    }
    @JavascriptInterface fun openModelPage(){
        activity.runOnUiThread {
            if(closed || activity.isFinishing || activity.isDestroyed)return@runOnUiThread
            val choices=arrayOf("E2B","E4B","12B")
            AlertDialog.Builder(activity).setTitle("Download in browser, then import")
                .setItems(arrayOf("Gemma 4 E2B","Gemma 4 E4B","Gemma 4 12B (experimental)")) { _, i ->
                    val spec=catalog.getValue(choices[i])
                    val url="https://huggingface.co/litert-community/gemma-4-${choices[i]}-it-litert-lm/blob/${spec.revision}/${spec.file.name}"
                    try{activity.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(url)))}
                    catch(e:Exception){downloadStatus="Could not open browser. Install or enable a browser."}
                }.setNegativeButton("Cancel",null).show()
        }
    }''')
edit(k,'if(closed||busy.get())return@runOnUiThread\n        val spec=catalog.getValue(choice)','''if(closed || activity.isFinishing || activity.isDestroyed)return@runOnUiThread
        if(busy.get()){downloadStatus="AI is busy. Finish or pause the current operation, then retry.";android.widget.Toast.makeText(activity,downloadStatus,android.widget.Toast.LENGTH_LONG).show();return@runOnUiThread}
        val spec=catalog.getValue(choice)''')
edit(k,'val remaining=maxOf(0L,spec.bytes-partial(spec).length())','''val remaining=maxOf(0L,spec.bytes-partial(spec).length())
        if(freeBytes()<remaining+512_000_000L){
            downloadStatus="Not enough free storage for Gemma 4 $choice. Free storage and retry."
            AlertDialog.Builder(activity).setTitle("Not enough storage").setMessage(downloadStatus).setPositiveButton("OK",null).show()
            return@runOnUiThread
        }
        downloadStatus="Confirm the Gemma 4 $choice download."''')
edit(k,'.setNegativeButton("Cancel",null).setPositiveButton("Download") { _,_ -> beginDownload(choice,spec) }.show()','.setNegativeButton("Cancel"){_,_->downloadStatus="Download cancelled. Press Download to try again."}.setOnCancelListener{downloadStatus="Download cancelled. Press Download to try again."}.setPositiveButton("Download") { _,_ -> beginDownload(choice,spec) }.show()')
edit(k,'if(closed||!busy.compareAndSet(false,true))return\n        pauseDownload=false;','''if(closed||!busy.compareAndSet(false,true)){downloadStatus="AI is busy. Try the download again.";return}
        downloadStatus="Preparing download…"
        pauseDownload=false;''')
edit(k,'status="Verified and installed Gemma 4 $choice. Starting model…";ok=true','status="Verified and installed Gemma 4 $choice. Starting model…";downloadStatus=status;ok=true')
edit(k,'status="Download paused or timed out. Press the model download button to resume."','status="Download paused or timed out. Press the model download button to resume.";downloadStatus=status')
edit(k,'status="Download not installed: ${e.message?.take(180) ?: "unknown error"}. Retry in AI settings."','status="Download not installed: ${e.message?.take(180) ?: "unknown error"}. Retry or use browser download in AI settings.";downloadStatus=status')
edit(k,'downloadBytes=n;status=if(verifying)','downloadBytes=n;status=if(verifying)')
# The status used during progress is still the native status; final failures are separate.
edit("local-model.js","  return {bind,connect,","""  function downloadAction(method){
    const bridge=native();
    if(!bridge||typeof bridge[method]!=="function")throw Error("Android download service unavailable. Reopen the app or install the latest APK.");
    bridge[method]();
  }
  return {bind,connect,""")
edit("local-model.js",'downloadModel:()=>native()?.downloadModel(),downloadSmallModel:()=>native()?.downloadSmallModel?.(),downloadXLModel:()=>native()?.downloadXLModel?.(),downloadRecommended:()=>native()?.downloadRecommended?.(),','downloadModel:()=>downloadAction("downloadModel"),downloadSmallModel:()=>downloadAction("downloadSmallModel"),downloadXLModel:()=>downloadAction("downloadXLModel"),downloadRecommended:()=>downloadAction("downloadRecommended"),openModelPage:()=>downloadAction("openModelPage"),')
edit("app.js","$('quickAIHint').textContent=active?state.status:rec==='NONE'?", "$('quickAIHint').textContent=active?state.status:state.downloadStatus|| (rec==='NONE'?")
edit("app.js","+' GB · one-time download. Recommendation is an estimate.';","+' GB · one-time download. Recommendation is an estimate.');")
edit("app.js","$('quickAIDownload').disabled=!!state.busy||rec==='NONE';","$('quickAIDownload').disabled=!!state.busy;")
edit("app.js","$('nativeDownloadHint').textContent=active?state.status:state.partialExists?","$('nativeDownloadHint').textContent=active?state.status:state.downloadStatus|| (state.partialExists?")
edit("app.js","'Recommended for current free resources: Gemma 4 '+rec;","'Recommended for current free resources: Gemma 4 '+rec);")
edit("app.js","function refreshAssistantConnection(){","""let downloadUIError="";
function runDownloadAction(method){
  downloadUIError="";
  for(const id of ['quickAIHint','nativeDownloadHint'])$(id).textContent="Opening download options…";
  try{AtriaLocalModel[method]();}
  catch(e){downloadUIError=e.message||"Download service unavailable.";for(const id of ['quickAIHint','nativeDownloadHint'])$(id).textContent=downloadUIError;}
}
function refreshAssistantConnection(){""")
# Keep bridge exceptions visible on subsequent polling without touching unrelated controls.
edit("app.js","const rec=state.recommended||'NONE', active=!!state.downloadActive;","const rec=state.recommended||'NONE', active=!!state.downloadActive;")
edit("app.js","$('quickAIDownload').onclick=()=>AtriaLocalModel.downloadRecommended();","$('quickAIDownload').onclick=()=>runDownloadAction('downloadRecommended');$('nativeBrowserDownload').hidden=false;$('nativeBrowserDownload').onclick=()=>runDownloadAction('openModelPage');")
for id,method in [('nativeDownload','downloadModel'),('nativeSmallDownload','downloadSmallModel'),('nativeXLDownload','downloadXLModel')]:
    edit("app.js",f"$('{id}').onclick=()=>AtriaLocalModel.{method}();",f"$('{id}').onclick=()=>runDownloadAction('{method}');")
# Put error in separate element so polling cannot erase it.
edit("index.html",'id="quickAIHint">Download a model once, then chat offline.</p>','id="quickAIHint">Download a model once, then chat offline.</p><p id="quickDownloadError" role="alert" hidden></p>')
edit("index.html",'id="nativeDownloadHint"></p>','id="nativeDownloadHint"></p><p id="nativeDownloadError" role="alert" hidden></p><button id="nativeBrowserDownload" hidden>Download in browser instead</button>')
edit("app.js",'downloadUIError="";\n  for(const id','downloadUIError="";\n  for(const id of ["quickDownloadError","nativeDownloadError"]) {$(id).hidden=true;$(id).textContent="";}\n  for(const id')
edit("app.js",'for(const id of [\'quickAIHint\',\'nativeDownloadHint\'])$(id).textContent=downloadUIError;','for(const id of ["quickDownloadError","nativeDownloadError"]){$(id).textContent=downloadUIError;$(id).hidden=false;}')
# Public display version stays 7; bump install version for this repair.
for file in ["android/build.gradle.kts","android/AndroidManifest.xml","scripts/test_v7_catalog.py"]:
    p=root/file;s=p.read_text();p.write_text(s.replace("70006","70007").replace("'7.0.6'","'7.0.7'"))
p=root/"release.json"
import json
release=json.loads(p.read_text());release["version"]="7.0.7";release["notes"]="V7 download repair: explicit confirmation, persistent error feedback, storage check and manual browser fallback. Ten apps unchanged.";p.write_text(json.dumps(release,indent=2)+"\n")
print("V7 download repair applied.")
