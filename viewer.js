// CPU depth buffer so the local gallery works even without WebGL or a server.
async function unpackMesh(model) {
  const bytes = Uint8Array.from(atob(model.mesh), c => c.charCodeAt(0));
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const points = new Int16Array(await new Response(stream).arrayBuffer());
  return Float32Array.from(points, n => n / 1000);
}

// Illustrative tag and cord aligned with library_beads.py, in millimetres.
function components(tag, model, style) {
  const tiny = tag === 6;
  const pocketHeight = tiny ? .6 : .8;
  const channelBottom = style === 'pause' ? (tiny ? .8 : 1.2) : (tiny ? 1.6 : 2);
  const cordZ = channelBottom + (tiny ? .9 : 1) + (style === "snap" ? 2.8 : 0);
  function cylinder(radius, length, transform) {
    const triangles = [];
    function point(i,z) {
      const t = i * Math.PI / 32;
      return transform(radius*Math.cos(t), radius*Math.sin(t), z);
    }
    for(let i=0;i<64;i++) {
      const a=point(i,0), b=point(i+1,0), c=point(i,length), d=point(i+1,length);
      triangles.push(...a,...b,...c, ...b,...d,...c,
        ...transform(0,0,0),...b,...a, ...transform(0,0,length),...c,...d);
    }
    return Float32Array.from(triangles);
  }
  return [
    cylinder(tag/2,tiny ? .4:.5,(x,y,z)=>[x,y,z+model.pause-pocketHeight]),
    cylinder(tiny ? .4:.5,model.w+1,(x,y,z)=>[z-(model.w+1)/2,x,y+cordZ])
  ];
}

function renderer(canvas, mesh, model, bead, tag, style, lid) {
  // Turn the printed lid over about Y so its flat face meets the rear rim.
  if(style==="snap"){
    // Snap lids print outside-down with their four catches upright.
    for(let i=2;i<lid.length;i+=3) lid[i]-=model.lid.t;
  } else if(lid) for(let i=0;i<lid.length;i+=3){lid[i]*=-1;lid[i+2]*=-1;}
  const ctx = canvas.getContext('2d');
  const width=canvas.width, height=canvas.height;
  const image=ctx.createImageData(width,height), pixels=image.data;
  const depth=new Float32Array(width*height);
  const [chip,cord]=components(tag,model,style);
  const paint=raw ? ['#f6ecdf','#cfbfae','#fff4e6','#cfbfae'] : bead.colors;
  const colors=[...paint.slice(0,3),paint[3]||paint[1],'#ffa51e','#008999',paint[4]||paint[1],bead.detail?.color||paint[2]].map(hex=>
    hex.slice(1).match(/../g).map(v=>parseInt(v,16)));
  const accentIndex=bead.accent?.part==='blobs' ? 2 : 1;
  const face=model.t-(bead.svg.blobs ? (tag===6 ? .6:.8) : 0);
  const floor=face-(tag===6 ? .4:.6);
  const centre=[0,0,model.t/2];
  for(let axis=0;axis<2;axis++){
    let min=Infinity,max=-Infinity;
    for(let i=axis;i<mesh.length;i+=3){min=Math.min(min,mesh[i]);max=Math.max(max,mesh[i]);}
    centre[axis]=(min+max)/2;
  }
  let radius=0;
  for(let i=0;i<mesh.length;i+=3){
    radius=Math.max(radius,Math.hypot(mesh[i]-centre[0],mesh[i+1]-centre[1],mesh[i+2]-centre[2]));
  }
  const baseScale=Math.min(width,height)*.444/radius;
  const projected=new Float32Array(Math.max(mesh.length,chip.length,cord.length,lid?.length||0));
  return function draw(yaw,pitch,inside,parts) {
    const gap=parts && lid ? radius*.87 : 0;
    const scale=gap ? baseScale*.66 : baseScale;
    const s=Math.sin(yaw), c=Math.cos(yaw), u=Math.sin(pitch), v=Math.cos(pitch);
    pixels.fill(0);
    depth.fill(-Infinity);
    function layer(points, material, alpha, dz=0) {
      for(let i=0;i<points.length;i+=3){
        const x=points[i]-centre[0],y=points[i+1]-centre[1],z=points[i+2]-centre[2]+dz;
        const rear=c*z-s*x;
        projected[i]=width/2+scale*(c*x+s*z);
        projected[i+1]=height/2-scale*(v*y-u*rear);
        projected[i+2]=scale*(u*y+v*rear);
      }
      for(let i=0;i<points.length;i+=9){
        const x=projected[i],y=projected[i+1],z=projected[i+2];
        const ax=projected[i+3]-x,ay=projected[i+4]-y,az=projected[i+5]-z;
        const bx=projected[i+6]-x,by=projected[i+7]-y,bz=projected[i+8]-z;
        const area=ax*by-ay*bx;
        if(area>=-1e-6) continue;
        const nx=bz*ay-az*by,ny=az*bx-ax*bz;
        const norm=Math.sqrt(nx*nx+ny*ny+area*area);
        const light=Math.max(0,(.42*nx+.54*ny-.73*area)/norm);
        let shade=.64+.39*light;
        const shine=36*Math.pow(Math.max(0,(.23*nx+.29*ny-.929*area)/norm),24);
        let index=material;
        if(index===0){
          const lo=Math.min(points[i+2],points[i+5],points[i+8]);
          const hi=Math.max(points[i+2],points[i+5],points[i+8]);
          // Darken the recessed pocket and through-hole where less light reaches.
          if(points===mesh && style==='glue' && Math.abs(hi-model.pause)<.002 && lo<=model.pause+.002) shade*=.77;
          if(lo>.7 && hi<face-.65) shade*=.72;
          if(Math.abs(lo-floor)<.002 && hi<=model.t+.01){
            index=bead.svg.seeds && points[i+1]<-1.65 ? 3 : 1;
          } else if(hi>face+.002) index=2;
          if(!raw && index===2 && model.detailBounds){
            const x=(points[i]+points[i+3]+points[i+6])/3;
            const y=(points[i+1]+points[i+4]+points[i+7])/3;
            if(model.detailBounds.some(([l,b,r,t])=>x>=l && x<=r && y>=b && y<=t)) index=7;
          }
          if(!raw && bead.accent && index===accentIndex){
            const x=(points[i]+points[i+3]+points[i+6])/3;
            const y=(points[i+1]+points[i+4]+points[i+7])/3;
            if(bead.key==='donut'){
              if(y>0 && Math.hypot(x,y)>(tag===6?1.75:2.5)) index=3;
            } else if(bead.key==='clover'){
              if(y<0 && Math.abs(x)>2) index=3;
            } else if(bead.svg.blush && y<-.3) index=6;
            else if(y<bead.accent.cutoff) index=3;
          }
        }
        const rgb=colors[index];
        const red=rgb[0]*shade+shine,green=rgb[1]*shade+shine,blue=rgb[2]*shade+shine;
        const x0=Math.max(0,Math.ceil(x+Math.min(0,ax,bx)));
        const x1=Math.min(width-1,Math.floor(x+Math.max(0,ax,bx)));
        const y0=Math.max(0,Math.ceil(y+Math.min(0,ay,by)));
        const y1=Math.min(height-1,Math.floor(y+Math.max(0,ay,by)));
        for(let py=y0;py<=y1;py++){
          let a=(x0-x)*by-(py-y)*bx,b=(py-y)*ax-(x0-x)*ay;
          for(let px=x0;px<=x1;px++,a+=by,b-=ay){
            if(a>1e-5 || b>1e-5 || a+b<area-1e-5) continue;
            const p=py*width+px, value=z+(az*a+bz*b)/area;
            if(value<=depth[p]) continue;
            depth[p]=value;
            pixels[4*p]=red; pixels[4*p+1]=green; pixels[4*p+2]=blue; pixels[4*p+3]=alpha;
          }
        }
      }
    }
    layer(mesh,0,inside?86:255,gap);
    if(lid) layer(lid,0,inside?86:255,gap ? -gap : 0);
    if(gap) layer(chip,4,255,style==="snap" ? -1.6 : 0);
    if(inside){
      depth.fill(-Infinity);
      layer(chip,4,255);
      layer(cord,5,255);
    }
    ctx.putImageData(image,0,0);
  };
}

function mountViewer(bead, models, tag) {
  const canvas=modal.querySelector('canvas'), hint=modal.querySelector('.hint');
  let yaw=-.34,pitch=.32,inside=false,parts=false,drag=null,draw,frame,style;
  const schedule=()=>{
    if(frame || !draw) return;
    frame=requestAnimationFrame(()=>{frame=0;draw(yaw,pitch,inside,parts);});
  };
  async function select(next) {
    style=next;
    const hasLid=!!models[next].lid;
    modal.querySelector('[data-view=parts]').hidden=!hasLid;
    modal.querySelector('.glueFiles').hidden=next!=='glue';
    modal.querySelector('.snapFiles').hidden=next!=='snap';
    modal.querySelector('.pauseFile').hidden=hasLid;
    if(parts && !hasLid) view('front');
    for(const b of modal.querySelectorAll('[data-model]')) b.setAttribute('aria-pressed',b.dataset.model===style);
    try{
      const mesh=await unpackMesh(models[next]);
      const lid=hasLid ? await unpackMesh(models[next].lid) : null;
      if(next!==style || !canvas.isConnected) return;
      draw=renderer(canvas,mesh,models[next],bead,tag,next,lid);
      schedule();
      canvas.dataset.model=next;
    }catch(error){
      console.error(error);
      canvas.parentNode.outerHTML=plate(bead);
    }
  }
  for(const b of modal.querySelectorAll('[data-model]')) b.onclick=()=>select(b.dataset.model);
  function view(mode){
    parts=mode==='parts';
    inside=mode==='inside';
    yaw=mode==='back'?Math.PI-.22:mode==='side'?Math.PI/2:inside?-.55:0;
    pitch=inside ? .94 : mode==='back' ? -.16 : 0;
    hint.textContent=inside?'Gold · NFC tag    /    Teal · cord (illustration)':'Swipe or drag to rotate';
    if(parts){
      yaw=-1.08;pitch=.22;
      hint.textContent='Body · NFC tag · lid';
    }
    for(const b of modal.querySelectorAll('[data-view]')) b.setAttribute('aria-pressed',b.dataset.view===mode);
    schedule();
  }
  for(const b of modal.querySelectorAll('[data-view]')) b.onclick=()=>view(b.dataset.view);
  function rotate(dx,dy){
    yaw+=dx;pitch+=dy;
    if(!inside && !parts) for(const b of modal.querySelectorAll('[data-view]')) b.setAttribute('aria-pressed','false');
    schedule();
  }
  canvas.onpointerdown=e=>{
    if(!e.isPrimary) return;
    canvas.setPointerCapture(e.pointerId);
    drag=[e.clientX,e.clientY];
  };
  canvas.onpointermove=e=>{
    if(!drag || !e.isPrimary) return;
    rotate((e.clientX-drag[0])*.014,(e.clientY-drag[1])*.014);
    drag=[e.clientX,e.clientY];
  };
  canvas.onlostpointercapture=()=>{drag=null;};
  canvas.onkeydown=e=>{
    const delta={ArrowLeft:[-.22,0],ArrowRight:[.22,0],ArrowUp:[0,-.22],ArrowDown:[0,.22]}[e.key];
    if(delta){e.preventDefault();rotate(...delta);}
  };
  select('glue');
}
