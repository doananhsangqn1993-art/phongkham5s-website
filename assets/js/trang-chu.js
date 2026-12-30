/* Chuyển động của trang chủ. Không dùng thư viện ngoài. Đặt lịch, video, đo lường nằm ở main.js. */
{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],kep=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),em=matchMedia('(prefers-reduced-motion:reduce)').matches,hep=()=>innerWidth<981;
document.body.classList.add('co-js');
// Trạng thái mở cửa hôm nay, tính theo giờ Việt Nam, giờ và ngày nghỉ lấy từ config.js
{const S=window.SITE||{},d=new Date(Date.now()+252e5),thu=d.getUTCDay(),m=d.getUTCHours()*60+d.getUTCMinutes(),ct=(S.weekend||[]).includes(thu),k=(ct?S.slotsWeekend:S.slots)||[],ph=t=>+t.slice(0,2)*60+ +t.slice(3),gio=n=>String(n/60|0).padStart(2,'0')+':'+String(n%60).padStart(2,'0'),e=$('#gio-mo');
if(e&&k.length){const a=ph(k[0]),b=ph(k[k.length-1])+(S.slotMinutes||30),nghi=(S.closedDates||[]).includes(d.toISOString().slice(0,10))||(S.closed||[]).includes(thu);
const [t,p]=nghi?['Hôm nay phòng khám nghỉ','Vẫn nhận đặt lịch']:m<a?['Hôm nay mở từ '+gio(a),'Khám đến '+gio(b)]:m<b?['Đang mở cửa','Khám đến '+gio(b)]:['Hôm nay đã đóng cửa','Vẫn nhận đặt lịch'],h=document.createElement('b');h.textContent=t;e.replaceChildren(h,p)}}
// Nền nước ở đầu trang (WebGL thuần, vẽ ở độ phân giải thấp cho nhẹ)
const cv=$('#nuoc'),gl=cv.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'});let mx=0,my=0,tx=0,ty=0;
if(gl){const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o},P=gl.createProgram();
gl.attachShader(P,sh(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0,1);}'));
gl.attachShader(P,sh(gl.FRAGMENT_SHADER,`precision highp float;uniform vec2 r,m;uniform float t,h;
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 s=fract(sin(vec4(0.,1.,57.,58.)+dot(i,vec2(1.,57.)))*43758.5453);return mix(mix(s.x,s.y,f.x),mix(s.z,s.w,f.x),f.y);}
float fb(vec2 p){return n2(p)*.55+n2(p*2.03+7.)*.3+n2(p*4.1+3.)*.15;}
void main(){vec2 u=gl_FragCoord.xy/r;float a=r.x/r.y;vec2 q=vec2(u.x*a,u.y);
vec2 w=vec2(fb(q*1.3+t*.07),fb(q*1.3-t*.06+4.));float f=fb(q*1.5+w*1.9+m*.25+t*.04);
vec2 c=mix(vec2(.83,.42),vec2(.55,.22),h);vec2 d=(u-c)*mix(vec2(1.42*clamp(a,1.72,1.9)*.62,.8),vec2(.8,1.45),h);
float e=length(d)+(f-.5)*.62;float k=1.-smoothstep(.36,.47,e);
vec3 A=vec3(.31,.83,.93),B=vec3(.06,.37,.77),G=vec3(.4,.78,.33);
vec3 col=mix(B,A,smoothstep(.3,.7,f));col=mix(col,G,smoothstep(.56,.8,w.y+(.5-u.y)*.25));
float l=pow(1.-abs(sin((f*5.+w.x*3.)*3.1416)),7.);col+=l*.2;col+=smoothstep(.09,.0,abs(e-.36))*.12;
gl_FragColor=vec4(mix(vec3(1.),col,k),1.);}`));
gl.linkProgram(P);if(gl.getProgramParameter(P,gl.LINK_STATUS)){gl.useProgram(P);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.bindAttribLocation(P,0,'p');const L=gl.getAttribLocation(P,'p');gl.enableVertexAttribArray(L);gl.vertexAttribPointer(L,2,gl.FLOAT,false,0,0);
const U=n=>gl.getUniformLocation(P,n),ur=U('r'),um=U('m'),ut=U('t'),uh=U('h');let hien=true,ch=0;
const co=()=>{const s=Math.min(.7,820/cv.clientWidth);cv.width=cv.clientWidth*s;cv.height=cv.clientHeight*s;gl.viewport(0,0,cv.width,cv.height)};new ResizeObserver(()=>{co();ve(performance.now(),1)}).observe(cv);
const doc=$('.bs'),ve=(t,mot)=>{ch=0;mx+=(tx-mx)*.06;my+=(ty-my)*.06;doc.style.setProperty('--mx',mx.toFixed(3));doc.style.setProperty('--my',my.toFixed(3));gl.uniform2f(ur,cv.width,cv.height);gl.uniform2f(um,mx,-my);gl.uniform1f(ut,t/1000+20);gl.uniform1f(uh,hep()?1:0);gl.drawArrays(gl.TRIANGLES,0,3);if(hien&&!em&&!mot)ch=requestAnimationFrame(ve)};
new IntersectionObserver(e=>{hien=e[0].isIntersecting;if(hien&&!ch)ch=requestAnimationFrame(ve)}).observe(cv);
if(!em&&matchMedia('(hover:hover)').matches)addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=e.clientY/innerHeight*2-1},{passive:true})}else cv.style.background='#dff3fa'}
// Khung hình đi dọc hệ tiết niệu: [tâm x, tâm y, bề rộng nhìn thấy]
const H=$('.hanh'),cam=$('#cam'),he=$('#he'),pn=$$('.khoa article'),nc=$$('.cham button'),K=[[500,800,1600],[352,470,760],[500,1040,760],[500,1230,560],[500,1130,1080]],muot=x=>x*x*(3-2*x);
const pos=el=>kep(-el.getBoundingClientRect().top/(el.offsetHeight-innerHeight));
const M=$('.mo'),den=$('.den'),nh=$('.mat-tien'),dh=$('.dong-ho'),chu=$$('[data-chu] span'),row=$('.phim-hang'),vid=$$('.phim-hang .video-card');
const khung=()=>{dang=0;const vh=innerHeight;
{const p=pos(H)*4.7,i=Math.min(3,p|0),f=p>=4?1:muot(kep((p-i-.45)/.55)),a=K[i],b=K[i+1],[x,y,w]=[0,1,2].map(j=>a[j]+(b[j]-a[j])*f),s=1600/w;cam.setAttribute('transform',`translate(500 800) scale(${s}) translate(${-x} ${-y})`);
const k=p<.72?-1:Math.min(3,Math.floor(p-.72));H.classList.toggle('b',k>=0);he.setAttribute('class',k<0?'':'s'+k);pn.forEach((e,j)=>{e.classList.toggle('on',j===k);e.classList.toggle('qua',j<k)});nc.forEach((e,j)=>e.classList.toggle('on',j===k));he.style.setProperty('--day',(.25+.75*kep(p/2.6)).toFixed(3))}
{const p=pos(M);M.style.setProperty('--q',muot(kep(p/.55)));M.style.setProperty('--t',kep((p-.5)/.25))}
{const p=hep()?kep((vh*.75-nh.getBoundingClientRect().top)/(vh*.6)):pos(den),d=muot(kep((p-.12)/.6)),g=990+Math.round(kep(p/.85)*9)*30;den.style.setProperty('--d',d);dh.textContent=(g/60|0)+':'+(g%60?'30':'00')}
{const n=chu.length;chu.forEach((e,i)=>e.classList.toggle('on',e.getBoundingClientRect().top<vh*(.82-.16*(i%7)/7)))}
};let dang=0;const goi=()=>{if(!dang)dang=requestAnimationFrame(khung)};addEventListener('scroll',goi,{passive:true});addEventListener('resize',goi);khung();
const cr=()=>{const c=innerWidth/2;vid.forEach(v=>{const x=v.offsetLeft-row.scrollLeft+v.offsetWidth/2;v.style.setProperty('--l',em?0:kep((x-c)/c,-1,1).toFixed(3))})};row.addEventListener('scroll',cr,{passive:true});addEventListener('resize',cr);cr();
nc.forEach((b,i)=>b.onclick=()=>scrollTo({top:scrollY+H.getBoundingClientRect().top+(H.offsetHeight-innerHeight)*(i+1.2)/4.7,behavior:em?'auto':'smooth'}))
$$('.mui button').forEach(b=>b.onclick=()=>row.scrollBy({left:b.dataset.d*284,behavior:em?'auto':'smooth'}));
}
