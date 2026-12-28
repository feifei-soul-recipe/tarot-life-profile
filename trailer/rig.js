// 攝影機。放進頁面裡用：F 是鏡頭的數字，shoot() 算一格（可以疊好幾個瞬間，做出動態模糊）
window.RIG=(async()=>{const {v3,m4,quat,ease}=await import('/kitchen/js/world.js');const D=Math.PI/180,UP=[0,1,0];
const F=window.F={on:true,x:0,y:.5,z:-4.9,yaw:0,pitch:0,roll:0,fov:62,fd:4,ap:.1,side:0,lift:0,self:false,step:0,amp:0,hand:0,seed:0};Object.assign(window,{v3,m4,quat,ease});
const noise=(t,s)=>Math.sin(t*1.13+s)*.5+Math.sin(t*2.37+s*2.1)*.3+Math.sin(t*4.9+s*3.7)*.2;
const lens=()=>{if(!F.on)return;const c=W.cam,t=W.st.t,h=F.hand,yaw=F.yaw+h*.0045*noise(t,1+F.seed),p=F.pitch+h*.0040*noise(t*1.1,5+F.seed),cp=Math.cos(p),f=[-Math.sin(yaw)*cp,Math.sin(p),Math.cos(yaw)*cp],rt=v3.norm(v3.cross(f,UP)),u0=v3.cross(rt,f),r=F.roll+h*.0025*noise(t*.8,9);
 const e=[F.x,F.y+h*.0025*noise(t*.9,3),F.z],tn=Math.tan(F.fov*D/2),vw=m4.look(e,v3.add(e,f),v3.add(v3.mul(u0,Math.cos(r)),v3.mul(rt,Math.sin(r)))),pr=m4.persp(F.fov,W.aspect,.05,40);pr[8]-=F.side;pr[9]-=F.lift;
 c.eye=e;c.vp=m4.mul(pr,vw);c.right=[vw[0],vw[4],vw[8]];c.up=[vw[1],vw[5],vw[9]];c.back=[vw[2],vw[6],vw[10]];Object.assign(c,{fwd:f,tn,side:F.side,lift:F.lift,ap:F.ap,fd:F.fd});
 if(window.S&&S.me)S.me.on=F.self;if(window.body){const m=body.me;Object.assign(m,{x:F.x,y:F.y,z:F.z,yaw:F.yaw,pitch:F.pitch});Object.assign(body.aim,m)}};
W.after.add(lens);
const cv=document.getElementById('scene'),t2=document.createElement('canvas');let cx,acc,img;const L=new Float32Array(256);for(let i=0;i<256;i++)L[i]=Math.pow(i/255,2.2);const Q=new Uint8ClampedArray(4097);for(let i=0;i<4097;i++)Q[i]=Math.round(255*Math.pow(i/4096,1/2.2));
// at(t)：這一刻鏡頭在哪裡；n：疊幾個瞬間；shut：快門開多久（格的幾分之幾）
// 走到哪一刻，就讓時間剛好走那麼多：人的腳步才對得上（後面兩個字母是上一次停在哪、停著的時候走多少）
let LT=-1e9;const go=(T,at,d)=>{at(T);W.update(T>LT+1e-6&&T-LT<.2?T-LT:d);LT=T};
window.EXPO=1.2;const lit=(f)=>{const e=W.st.exposure;W.st.exposure=e*EXPO;f();W.st.exposure=e};window.shoot=(t,at,{n=1,shut=.5,fps=24,q=.95}={})=>{const [w,h]=W.size;if(t2.width!==w||t2.height!==h||!cx){t2.width=w;t2.height=h;cx=t2.getContext('2d',{willReadFrequently:true});acc=new Float32Array(w*h*3)}const dt=1/fps;
 if(n===1){go(t,at,dt);lit(()=>W.render());cx.drawImage(cv,0,0);return t2.toDataURL('image/jpeg',q).slice(23)}
 acc.fill(0);for(let k=0;k<n;k++){go(t+dt*shut*k/n,at,dt*shut/n);lit(()=>W.render());cx.drawImage(cv,0,0);const d=cx.getImageData(0,0,w,h).data;for(let i=0,j=0;i<d.length;i+=4,j+=3){acc[j]+=L[d[i]];acc[j+1]+=L[d[i+1]];acc[j+2]+=L[d[i+2]]}}
 img=cx.createImageData(w,h);const o=img.data,s=4096/n;for(let i=0,j=0;i<o.length;i+=4,j+=3){o[i]=Q[acc[j]*s|0];o[i+1]=Q[acc[j+1]*s|0];o[i+2]=Q[acc[j+2]*s|0];o[i+3]=255}cx.putImageData(img,0,0);return t2.toDataURL('image/jpeg',q).slice(23)};
// 跳過這一格：不畫，但時間要切得跟 shoot 一模一樣，分段算出來的腳步才接得起來。n=0 是正式開始之前先走的那幾秒
window.skip=(t,at,{n=0,shut=.5,fps=24}={})=>{if(!n)return go(t,at,1/fps);const dt=1/fps;for(let k=0;k<n;k++)go(n===1?t:t+dt*shut*k/n,at,n===1?dt:dt*shut/n)};
return 1})();
