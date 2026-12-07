package com.atriaone.syncpreview;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
public class UpdateTest {
    static byte[] b(String s){return s.getBytes(StandardCharsets.UTF_8);}
    static Map<String,byte[]> files(String body){
        Map<String,byte[]> m=new LinkedHashMap<>();
        for(String p:new String[]{"index.html","app.js","reasoning.js","knowledge.js","release.json"})m.put(p,b("sample "+p));
        m.put("data/knowledge.json",b(body));return m;
    }
    static byte[] manifest(long seq,String version,Map<String,byte[]> f)throws Exception{
        StringBuilder s=new StringBuilder("ATRIA-ANDROID-WEB-1\nversion\t"+version+"\nsequence\t"+seq+"\nsource\t"+"a".repeat(40)+"\n");
        for(Map.Entry<String,byte[]> e:f.entrySet())s.append(e.getKey()).append('\t').append(WebUpdates.hash(e.getValue())).append('\t').append(e.getValue().length).append('\n');
        return b(s.toString());
    }
    static class Feed implements WebUpdates.Transport{
        byte[] manifest;Map<String,byte[]> files;boolean fail;int downloads;
        public byte[] get(String path,int limit)throws Exception{
            if(fail)throw new IOException("offline");
            if(path.equals("manifest.tsv"))return manifest;
            downloads++;byte[] v=files.get(path.substring(5));if(v==null)throw new IOException("not found");return v;
        }
    }
    static void check(boolean v,String name){if(!v)throw new AssertionError(name);System.out.println("PASS "+name);}
    static void rejects(WebUpdates u,String name)throws Exception{try{u.check();throw new AssertionError(name);}catch(IOException expected){System.out.println("PASS "+name);}}
    public static void main(String[] args)throws Exception{
        File root=Files.createTempDirectory("atria-update-test").toFile();
        try{
            Feed f=new Feed();Map<String,byte[]> base=files("old knowledge");f.files=files("new knowledge");f.manifest=manifest(100,"6.2.0",f.files);
            WebUpdates u=new WebUpdates(root,p->{byte[] a=base.get(p);if(a==null)throw new FileNotFoundException();return new ByteArrayInputStream(a);},f);
            check(u.check(),"valid approved update installs");
            check(f.downloads==1,"unchanged bundled files reused");
            check(u.pending(),"new code waits for safe reload");
            check(new String(u.open("data/knowledge.json").readAllBytes()).equals("new knowledge"),"knowledge available immediately");
            u.activate();check(!u.pending(),"safe reload activates code");
            check(!u.check(),"same release no-op");
            f.files=files("second knowledge");f.manifest=manifest(101,"6.3.0",f.files);
            f.files.put("data/knowledge.json",b("tampered"));rejects(u,"checksum mismatch rejected");
            check(u.latest.manifest.sequence==100,"bad update keeps previous version");
            f.files=files("second knowledge");check(u.check(),"next valid update installs");
            f.manifest=manifest(99,"6.2.0",f.files);rejects(u,"downgrade rejected");
            f.manifest=manifest(102,"6.1.0",f.files);rejects(u,"old app version rejected");
            Map<String,byte[]> bad=files("bad");bad.put("../escape.js",b("bad"));
            f.manifest=manifest(103,"6.3.0",bad);rejects(u,"path traversal rejected");
            f.fail=true;rejects(u,"offline failure preserves data");
            WebUpdates restarted=new WebUpdates(root,p->{throw new FileNotFoundException();},f);
            check(restarted.active.manifest.sequence==101,"restart selects latest verified offline release");
            check(new String(restarted.open("data/knowledge.json").readAllBytes()).equals("second knowledge"),"offline knowledge survives restart");
        }finally{WebUpdates.remove(root);}
    }
}
