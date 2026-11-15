// Compare Chrome PNG screenshots using Node built-ins, without image dependencies.
import fs from 'node:fs/promises';
import path from 'node:path';
import zlib from 'node:zlib';
const before=process.argv[2]||'artifacts/refactor-10c/ui-before';
const after=process.argv[3]||'artifacts/refactor-10c/ui-after';
const output=process.argv[4]||'artifacts/refactor-10c/ui-comparison.json';
function pixels(png){
  let width,height,channels;const chunks=[];
  for(let offset=8;offset<png.length;){
    const length=png.readUInt32BE(offset),type=png.toString('ascii',offset+4,offset+8),data=png.subarray(offset+8,offset+8+length);
    if(type==='IHDR'){
      width=data.readUInt32BE(0);height=data.readUInt32BE(4);
      if(data[8]!==8||![2,6].includes(data[9])||data[12]!==0)throw Error('Unsupported screenshot PNG');
      channels=data[9]===2?3:4;
    }
    if(type==='IDAT')chunks.push(data);
    offset+=length+12;
  }
  const raw=zlib.inflateSync(Buffer.concat(chunks)),stride=width*channels;
  const decoded=Buffer.alloc(height*stride);
  let cursor=0;
  for(let y=0;y<height;y++){
    const filter=raw[cursor++];
    for(let x=0;x<stride;x++){
      const index=y*stride+x,a=x>=channels?decoded[index-channels]:0,
        b=y?decoded[index-stride]:0,c=y&&x>=channels?decoded[index-stride-channels]:0;
      let prediction=0;
      if(filter===1)prediction=a;
      else if(filter===2)prediction=b;
      else if(filter===3)prediction=Math.floor((a+b)/2);
      else if(filter===4){const p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c);prediction=pa<=pb&&pa<=pc?a:pb<=pc?b:c;}
      else if(filter!==0)throw Error('Invalid PNG filter');
      decoded[index]=(raw[cursor++]+prediction)&255;
    }
  }
  return {width,height,channels,decoded};
}
const manifest=JSON.parse(await fs.readFile(path.join(before,'manifest.json'),'utf8'));
const results=[];
for(const row of manifest){
  const filename=row.name+'.png';
  const [a,b]=await Promise.all([fs.readFile(path.join(before,filename)).then(pixels),fs.readFile(path.join(after,filename)).then(pixels)]);
  if(a.width!==b.width||a.height!==b.height||a.channels!==b.channels)throw Error('Dimensions differ: '+filename);
  let changed=0,minX=a.width,minY=a.height,maxX=-1,maxY=-1;
  for(let offset=0;offset<a.decoded.length;offset+=a.channels)
    if(!a.decoded.subarray(offset,offset+a.channels).equals(b.decoded.subarray(offset,offset+a.channels))){
      changed++;const pixel=offset/a.channels,x=pixel%a.width,y=Math.floor(pixel/a.width);
      minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y);
    }
  results.push({name:row.name,width:a.width,height:a.height,changedPixels:changed,
    bounds:changed?{minX,minY,maxX,maxY}:null});
}
await fs.writeFile(output,JSON.stringify(results,null,2));
console.log(JSON.stringify({states:results.length,identical:results.filter(row=>!row.changedPixels).length,
  differences:results.filter(row=>row.changedPixels)}));
if(results.some(row=>row.changedPixels))process.exitCode=1;
