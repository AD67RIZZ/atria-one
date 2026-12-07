package com.atriaone.syncpreview;

import java.io.*;
import java.net.URL;
import javax.net.ssl.HttpsURLConnection;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.util.*;

final class WebUpdates {
    static final String FEED="https://raw.githubusercontent.com/AD67RIZZ/atria-one/android-signed/";
    static final int MAX_FILE=16*1024*1024, MAX_TOTAL=96*1024*1024, MAX_FILES=4096;
    static final String BASE_VERSION="6.8.0";
    interface Transport { byte[] get(String path,int limit) throws Exception; }
    interface Bundled { InputStream open(String path) throws IOException; }
    static final class Remote implements Transport {
        public byte[] get(String path,int limit) throws Exception {
            if(!path.equals("manifest.tsv")&&!path.equals("manifest.sig")&&(!path.startsWith("site/")||!validPath(path.substring(5))))throw new IOException("Invalid update path");
            HttpsURLConnection c=(HttpsURLConnection)new URL(FEED+path).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(8000);c.setReadTimeout(12000);
            c.setRequestProperty("Cache-Control","no-cache");c.setRequestProperty("Accept-Encoding","identity");
            try{if(c.getResponseCode()!=200)throw new IOException("Update server unavailable");
                if(c.getContentLengthLong()>limit)throw new IOException("Update file too large");
                try(InputStream in=c.getInputStream()){return read(in,limit);}
            }finally{c.disconnect();}
        }
    }
    static byte[] read(InputStream in,int limit)throws IOException{
        ByteArrayOutputStream out=new ByteArrayOutputStream();
        byte[] b=new byte[8192];int n;
        while((n=in.read(b))!=-1){if(n>limit-out.size())throw new IOException("Update exceeds size limit");out.write(b,0,n);}
        return out.toByteArray();
    }
    static boolean validPath(String p){
        if(p==null||p.length()>220||!p.matches("[A-Za-z0-9_-][A-Za-z0-9_.-]*(/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*"))return false;
        for(String x:p.split("/"))if(x.equals(".")||x.equals(".."))return false;
        if(p.contains("..")||p.equals("export-bridge.js")||p.equals("sw.js")||p.startsWith("android/"))return false;
        if(p.contains("/")&&!p.startsWith("tools/")&&!p.startsWith("assets/")&&!p.startsWith("data/"))return false;
        return p.matches(".*\\.(html|js|css|json|webmanifest|svg|png|jpg|jpeg|webp|woff2|txt|webm|mp4)$");
    }
    static String hash(byte[] b)throws Exception{
        byte[] d=MessageDigest.getInstance("SHA-256").digest(b);
        StringBuilder s=new StringBuilder(64);
        for(byte x:d)s.append(String.format(Locale.ROOT,"%02x",x&255));
        return s.toString();
    }
    static int compareVersion(String a,String b){
        String[] aa=a.split("\\."),bb=b.split("\\.");
        for(int i=0;i<3;i++){int n=Integer.compare(Integer.parseInt(aa[i]),Integer.parseInt(bb[i]));if(n!=0)return n;}return 0;
    }
    static final class Entry {
        final String path,sha;final int size;
        Entry(String path,String sha,int size){this.path=path;this.sha=sha;this.size=size;}
    }
    static final class Manifest {
        final long sequence;final String version,source;final Map<String,Entry> entries;final byte[] raw;
        Manifest(byte[] bytes)throws Exception{
            if(bytes.length>1024*1024)throw new IOException("Manifest too large");
            raw=bytes;String[] lines=new String(bytes,StandardCharsets.UTF_8).split("\\r?\\n");
            if(lines.length<5||!lines[0].equals("ATRIA-ANDROID-WEB-1"))throw new IOException("Unsupported update format");
            if(!lines[1].matches("version\\t\\d{1,6}\\.\\d{1,6}\\.\\d{1,6}")||!lines[2].matches("sequence\\t[1-9]\\d{0,17}")||!lines[3].matches("source\\t[a-f0-9]{40}"))throw new IOException("Invalid update metadata");
            version=lines[1].split("\\t")[1];sequence=Long.parseLong(lines[2].split("\\t")[1]);source=lines[3].split("\\t")[1];
            if(compareVersion(version,BASE_VERSION)<0)throw new IOException("Older update rejected");
            Map<String,Entry> m=new LinkedHashMap<>();long total=0;
            for(int i=4;i<lines.length;i++){
                String[] f=lines[i].split("\\t",-1);
                if(f.length!=3||!validPath(f[0])||!f[1].matches("[a-f0-9]{64}")||!f[2].matches("[0-9]{1,9}"))throw new IOException("Invalid manifest entry");
                int size=Integer.parseInt(f[2]);total+=size;
                if(size>MAX_FILE||total>MAX_TOTAL||m.size()>=MAX_FILES||m.containsKey(f[0]))throw new IOException("Update exceeds limits or has duplicates");
                m.put(f[0],new Entry(f[0],f[1],size));
            }
            for(String p:new String[]{"index.html","app.js","reasoning.js","knowledge.js","release.json","data/knowledge.json"})
                if(!m.containsKey(p))throw new IOException("Missing required app file");
            entries=Collections.unmodifiableMap(m);
        }
    }
    static final class Release {
        final File dir;final Manifest manifest;
        Release(File dir,Manifest manifest){this.dir=dir;this.manifest=manifest;}
        InputStream open(String path)throws IOException{
            if(!manifest.entries.containsKey(path))throw new FileNotFoundException(path);
            return new FileInputStream(new File(dir,path));
        }
    }
    final File root;final Bundled bundled;final Transport transport;final PublicKey publisherKey;
    volatile Release active,latest;
    private long highWater;
    WebUpdates(File root,Bundled bundled,Transport transport,byte[] publicDer)throws Exception{
        this.root=root;this.bundled=bundled;this.transport=transport;
        publisherKey=KeyFactory.getInstance("RSA").generatePublic(new X509EncodedKeySpec(publicDer));
        if(!(publisherKey instanceof java.security.interfaces.RSAPublicKey)||((java.security.interfaces.RSAPublicKey)publisherKey).getModulus().bitLength()<3072)throw new IOException("Publisher key must be RSA 3072 or stronger");
        if(!root.exists()&&!root.mkdirs())throw new IOException("Cannot create update storage");
        File watermark=new File(root,"accepted-sequence");
        if(watermark.isFile())try{highWater=Long.parseLong(new String(Files.readAllBytes(watermark.toPath()),StandardCharsets.US_ASCII).trim());if(highWater<0)throw new IOException("Invalid update history");}catch(NumberFormatException e){throw new IOException("Invalid update history",e);}
        List<Release> good=new ArrayList<>();
        File[] children=root.listFiles();
        if(children!=null)for(File f:children){
            if(f.getName().startsWith("stage-")){remove(f);continue;}
            if(!f.getName().matches("r-[1-9]\\d{0,17}"))continue;
            try{Release r=verify(f);if(!f.getName().equals("r-"+r.manifest.sequence))throw new IOException("Wrong directory");good.add(r);}catch(Exception e){remove(f);}
        }
        good.sort((a,b)->Long.compare(b.manifest.sequence,a.manifest.sequence));
        if(!good.isEmpty()){active=latest=good.get(0);highWater=Math.max(highWater,latest.manifest.sequence);for(int i=2;i<good.size();i++)remove(good.get(i).dir);}
    }
    void authenticate(byte[] manifest,byte[] signature)throws Exception{
        if(signature.length<256||signature.length>1024)throw new IOException("Invalid update signature size");
        Signature verifier=Signature.getInstance("SHA256withRSA");
        verifier.initVerify(publisherKey);verifier.update(manifest);
        try{if(!verifier.verify(signature))throw new IOException("Update publisher signature rejected");}catch(SignatureException e){throw new IOException("Update publisher signature rejected",e);}
    }
    Release verify(File dir)throws Exception{
        byte[] raw;try(InputStream in=new FileInputStream(new File(dir,"manifest.tsv"))){raw=read(in,1024*1024);}
        byte[] sig;try(InputStream in=new FileInputStream(new File(dir,"manifest.sig"))){sig=read(in,1024);}
        authenticate(raw,sig);Manifest m=new Manifest(raw);
        for(Entry e:m.entries.values()){
            File f=new File(dir,e.path);if(!f.isFile()||f.length()!=e.size)throw new IOException("Incomplete update");
            try(InputStream in=new FileInputStream(f)){if(!hash(read(in,e.size)).equals(e.sha))throw new IOException("Corrupt update");}
        }
        return new Release(dir,m);
    }
    static void remove(File f){File[] children=f.listFiles();if(children!=null)for(File x:children)remove(x);f.delete();}
    static boolean matches(byte[] b,Entry e)throws Exception{return b.length==e.size&&hash(b).equals(e.sha);}
    byte[] reuse(Release r,Entry e)throws Exception{
        if(r!=null){Entry old=r.manifest.entries.get(e.path);if(old!=null&&old.sha.equals(e.sha)&&old.size==e.size){
            try(InputStream in=r.open(e.path)){byte[] b=read(in,e.size);if(matches(b,e))return b;}catch(IOException ignored){}
        }}
        try(InputStream in=bundled.open(e.path)){byte[] b=read(in,e.size);if(matches(b,e))return b;}catch(IOException ignored){}
        return null;
    }
    synchronized boolean check()throws Exception{
        byte[] raw=transport.get("manifest.tsv",1024*1024),sig=transport.get("manifest.sig",1024);
        authenticate(raw,sig);Manifest m=new Manifest(raw);
        if(m.sequence<highWater)throw new IOException("Older update rejected by release history");
        Release previous=latest;
        if(previous!=null){
            if(m.sequence<previous.manifest.sequence||compareVersion(m.version,previous.manifest.version)<0)throw new IOException("Older update rejected");
            if(m.sequence==previous.manifest.sequence){
                if(!Arrays.equals(m.raw,previous.manifest.raw))throw new IOException("Conflicting update sequence");
                return false;
            }
        }
        File stage=Files.createTempDirectory(root.toPath(),"stage-").toFile();
        try{
            for(Entry e:m.entries.values()){
                byte[] b=reuse(previous,e);
                if(b==null)b=transport.get("site/"+e.path,e.size);
                if(!matches(b,e))throw new IOException("Update checksum mismatch: "+e.path);
                File dest=new File(stage,e.path);
                if(!dest.getParentFile().isDirectory()&&!dest.getParentFile().mkdirs())throw new IOException("Cannot store file");
                try(FileOutputStream out=new FileOutputStream(dest)){out.write(b);out.getFD().sync();}
            }
            try(FileOutputStream out=new FileOutputStream(new File(stage,"manifest.tsv"))){out.write(m.raw);out.getFD().sync();}
            try(FileOutputStream out=new FileOutputStream(new File(stage,"manifest.sig"))){out.write(sig);out.getFD().sync();}
            verify(stage);
            File dest=new File(root,"r-"+m.sequence);
            Files.move(stage.toPath(),dest.toPath(),StandardCopyOption.ATOMIC_MOVE);
            latest=new Release(dest,m);
            highWater=Math.max(highWater,m.sequence);
            File mark=new File(root,"accepted-sequence.tmp");
            try(FileOutputStream out=new FileOutputStream(mark)){out.write(Long.toString(highWater).getBytes(StandardCharsets.US_ASCII));out.getFD().sync();}
            Files.move(mark.toPath(),new File(root,"accepted-sequence").toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
            // Retain active code and one new release; never delete a file used by an open WebView.
            File[] children=root.listFiles();if(children!=null)for(File f:children)
                if(f.getName().matches("r-[1-9]\\d{0,17}")&&!f.equals(dest)&&(active==null||!f.equals(active.dir))&&(previous==null||!f.equals(previous.dir)))remove(f);
            return true;
        }finally{if(stage.exists())remove(stage);}
    }
    boolean pending(){return latest!=null&&latest!=active;}
    void activate(){if(latest!=null)active=latest;}
    String version(){return latest==null?BASE_VERSION:latest.manifest.version;}
    InputStream open(String p)throws IOException{
        if(p.equals("export-bridge.js"))return bundled.open(p);
        Release r=p.equals("data/knowledge.json")?latest:active;
        if(r!=null)return r.open(p);
        return bundled.open(p);
    }
}
