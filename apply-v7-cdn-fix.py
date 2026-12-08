from pathlib import Path
import sys,json
root=Path(sys.argv[1])
def edit(file,old,new):
 p=root/file;s=p.read_text();assert s.count(old)==1,(file,old[:80],s.count(old));p.write_text(s.replace(old,new,1))
j='android/src/com/atriaone/preview/ModelDownload.java'
edit(j,'h.equals("cas-bridge.xethub.hf.co")','h.equals("cas-bridge.xethub.hf.co")||h.equals("cas-bridge.xethub-eu.hf.co")||h.equals("us.aws.cdn.hf.co")||h.equals("us.gcp.cdn.hf.co")||h.equals("eu.aws.cdn.hf.co")||h.equals("eu.gcp.cdn.hf.co")||h.equals("cas-server.xethub.hf.co")||h.equals("cas-server.xethub-eu.hf.co")||h.equals("transfer.xethub.hf.co")||h.equals("transfer.xethub-eu.hf.co")')
edit(j,'throw new IOException("Unapproved model download host");','throw new IOException("Unapproved model download host: "+u.getHost());')
edit(j,'u=new URL(u,location);c.disconnect();continue;','u=new URL(u,location);c.disconnect();continue;')
t='android/test/ModelDownloadTest.java'
edit(t,'ok(ModelDownload.offsetFor(200,null,3,data.length)==0);','''for(String host:new String[]{"us.aws.cdn.hf.co","us.gcp.cdn.hf.co","eu.aws.cdn.hf.co","eu.gcp.cdn.hf.co","cas-bridge.xethub-eu.hf.co","cas-server.xethub.hf.co","cas-server.xethub-eu.hf.co","transfer.xethub.hf.co","transfer.xethub-eu.hf.co"}){
    ok(ModelDownload.allowed(new URL("https://"+host+"/file")));
    ok(!ModelDownload.allowed(new URL("https://"+host+".evil.example/file")));
    ok(!ModelDownload.allowed(new URL("http://"+host+"/file")));
   }
   ok(!ModelDownload.allowed(new URL("https://user@us.aws.cdn.hf.co/file")));
   ok(ModelDownload.offsetFor(200,null,3,data.length)==0);''')
edit('index.html','All apps · 14','All apps · 10')
for file in ['android/build.gradle.kts','android/AndroidManifest.xml','scripts/test_v7_catalog.py']:
 p=root/file;p.write_text(p.read_text().replace('70008','70009').replace("'7.0.8'","'7.0.9'"))
p=root/'release.json';r=json.loads(p.read_text());r['version']='7.0.9';r['notes']='V7 official model CDN compatibility repair, exact host errors and accurate app count. SHA-256 and file-size validation retained.';p.write_text(json.dumps(r,indent=2)+'\n')
# Exercise the same Java downloader against the actual pinned URLs, both fresh and resumed.
(root/'android/test/ModelDownloadLiveTest.java').write_text("""package com.atriaone.syncpreview;
import java.io.*;
import javax.net.ssl.HttpsURLConnection;
public final class ModelDownloadLiveTest {
 public static void main(String[] args)throws Exception{
  String[] choices={"E2B","E4B","12B"};
  String[] revs={"b3ca0d2f076785a8f4b2219ddbd2bdb99954eae1","2eee7ac325f20eb8c9ac1d0e972f7c84663062da","1610283"};
  long[] sizes={2588147712L,3659530240L,6883278368L};
  for(int i=0;i<choices.length;i++){
   String choice=choices[i],url="https://huggingface.co/litert-community/gemma-4-"+choice+"-it-litert-lm/resolve/"+revs[i]+"/gemma-4-"+choice+"-it.litertlm";
   for(long offset:new long[]{0,1048576}){
    HttpsURLConnection c=ModelDownload.open(url,offset,()->false);
    try{
     int code=c.getResponseCode();
     long actual=ModelDownload.offsetFor(code,c.getHeaderField("Content-Range"),offset,sizes[i]);
     if(actual!=offset)throw new IOException("Resume not supported: "+choice);
     long length=c.getContentLengthLong();
     if(length>=0&&length!=sizes[i]-offset)throw new IOException("Unexpected size: "+choice);
     try(InputStream in=c.getInputStream()){
      if(in.readNBytes(4096).length!=4096)throw new EOFException("Model stream incomplete: "+choice);
     }
     System.out.println("LIVE PASS "+choice+" offset="+offset+" HTTP="+code+" host="+c.getURL().getHost()+" length="+length);
    }finally{c.disconnect();}
   }
  }
 }
}""")
print('Official CDN patch applied')
