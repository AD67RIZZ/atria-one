from pathlib import Path
import sys,json
root=Path(sys.argv[1])
def edit(file,old,new):
 p=root/file;s=p.read_text();assert s.count(old)==1,(file,old[:80],s.count(old));p.write_text(s.replace(old,new,1))
edit('android/src/com/atriaone/preview/MainActivity.java','for(int i=0;i<Math.min(20,data.getClipData().getItemCount());i++){','if(data.getClipData().getItemCount()>300){Toast.makeText(this,"Select no more than 300 files.",Toast.LENGTH_LONG).show();cb.onReceiveValue(null);return;}for(int i=0;i<data.getClipData().getItemCount();i++){')
edit('android/src/com/atriaone/preview/MainActivity.java','catch(Exception e){upload=null;cb.onReceiveValue(null);}return true;','catch(Exception e){upload=null;cb.onReceiveValue(null);Toast.makeText(MainActivity.this,"Could not open the file picker.",Toast.LENGTH_LONG).show();}return true;')
edit('tools/special-core.js','return {split,deals,decide,plan,search,tree,duplicates};','''function redactionBox(a,b,w,h){
 const x0=Math.max(0,Math.min(w,Math.floor(Math.min(a[0],b[0])))),y0=Math.max(0,Math.min(h,Math.floor(Math.min(a[1],b[1]))));
 const x1=Math.max(0,Math.min(w,Math.ceil(Math.max(a[0],b[0])))),y1=Math.max(0,Math.min(h,Math.ceil(Math.max(a[1],b[1]))));
 return x1>x0&&y1>y0?[x0,y0,x1-x0,y1-y0]:null;
}
return {split,deals,decide,plan,search,tree,duplicates,redactionBox};''')
edit('tools/special.js','let original=null,boxes=[],start=null;','let original=null,boxes=[],start=null,loadId=0;')
edit('tools/special.js','f.onchange=async()=>{try{const file=f.files[0];if(!file)return;','f.onchange=async()=>{const id=++loadId;original?.close();original=null;boxes=[];start=null;canvas.hidden=true;canvas.width=1;canvas.height=1;try{const file=f.files[0];if(!file){result("Choose an image first.");return;}')
edit('tools/special.js','const bmp=await createImageBitmap(file);if(bmp.width*bmp.height>32e6)','const bmp=await createImageBitmap(file);if(id!==loadId){bmp.close();return;}if(bmp.width*bmp.height>32e6)')
edit('tools/special.js',"result('Drag over private details to cover them.');}catch(e){result(e.message)}};","result('Drag over private details to cover them.');}catch(e){if(id===loadId)result(e.message||'Could not open image.')}};")
edit('tools/special.js','paint([...start,p[0]-start[0],p[1]-start[1]])','paint(SevenCore.redactionBox(start,p,canvas.width,canvas.height))')
edit('tools/special.js','boxes.push([...start,p[0]-start[0],p[1]-start[1]]);','const box=SevenCore.redactionBox(start,p,canvas.width,canvas.height);if(box)boxes.push(box);')
edit('tools/special.js',"canvas.toBlob(b=>{if(b)exportFile('redacted.png',b);else result('Export failed.');},'image/png');result('Check the exported image before sharing. Original stays unchanged.');","const id=loadId;return new Promise((resolve,reject)=>canvas.toBlob(b=>{if(id!==loadId){reject(Error('Image changed. Export the current image again.'));return;}if(!b){reject(Error('Export failed.'));return;}if(b.size>33554432){reject(Error('Export exceeds 32 MB. Use a smaller image.'));return;}exportFile('redacted.png',b);result('Export requested. Check the saved image before sharing. Original stays unchanged.');resolve();},'image/png'));")
p=root/'scripts/test_special.cjs';p.write_text(p.read_text()+'''\na.deepEqual(c.redactionBox([9.8,8.2],[1.2,2.9],10,10),[1,2,9,7]);\na.deepEqual(c.redactionBox([-4,-2],[12,13],10,10),[0,0,10,10]);\na.equal(c.redactionBox([12,12],[13,13],10,10),null);\nconsole.log('PASS: redaction geometry, clipping and reverse drag.');\n''')
assert json.loads((root/'release.json').read_text())['version']=='7.0.7'
for file in ['android/build.gradle.kts','android/AndroidManifest.xml','scripts/test_v7_catalog.py']:
 p=root/file;p.write_text(p.read_text().replace('70007','70008').replace("'7.0.7'","'7.0.8'"))
p=root/'release.json';r=json.loads(p.read_text());r['version']='7.0.8';r['notes']='V7 quality fixes: download repair retained, file picker capacity corrected, safer screenshot redaction and export errors.';p.write_text(json.dumps(r,indent=2)+'\n')
print('Quality patch applied')
