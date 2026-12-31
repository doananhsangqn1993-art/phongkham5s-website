/* Chuyển động của trang chủ. Không dùng thư viện ngoài. Đặt lịch, video, đo lường nằm ở main.js. */
{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],kep=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),em=matchMedia('(prefers-reduced-motion:reduce)').matches,tl=()=>window.TY_LE||1,hep=()=>innerWidth/tl()<981,
// Khi trang bị phóng (khung-dien-thoai.js), getBoundingClientRect có thể tính theo điểm ảnh đã phóng: do = hệ số đó, cao = chiều cao màn hình cùng đơn vị
doz=()=>tl()===1?1:document.body.getBoundingClientRect().width/document.body.offsetWidth,cao=()=>innerHeight*doz()/tl();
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
// Hình giải phẫu 3D: bốn chuỗi ảnh a (tiết niệu), c (nam khoa rồi niệu đạo), b (niệu nữ), d (bàng quang chức năng), vẽ lên canvas theo vị trí cuộn
const H=$('.hanh'),hinh=$('.hinh'),o3=$('canvas',hinh),c3=o3.getContext('2d'),gc=$$('b',hinh),pn=$$('.khoa article'),nc=$$('.cham button'),muot=x=>x*x*(3-2*x);
const SO={a:26,b:18,c:33,d:18},NET=['a00','a25','c16','b17','c32','d17'],anh3={},nap=n=>{const i=new Image;i.onload=()=>{anh3[n]=i;goi()};i.src='assets/img/giai-phau/'+n+'.webp'},ten=(s,i)=>s+String(i).padStart(2,'0');
new IntersectionObserver((e,o)=>{if(!e.some(x=>x.isIntersecting))return;o.disconnect();NET.forEach(n=>nap(n+'-l'));if(!em)for(const s in SO)for(let i=0;i<SO[s];i+=hep()?2:1)nap(ten(s,i))},{rootMargin:'120% 0px'}).observe(H);
// Ảnh gần khung f nhất đã tải xong; đứng yên ở điểm dừng thì lấy ảnh nét (-l)
const lay=(s,f)=>{const i=Math.round(f),n=ten(s,i);if(Math.abs(f-i)<.02&&anh3[n+'-l'])return anh3[n+'-l'];for(let d=0;d<SO[s];d++)for(const j of [i-d,i+d])if(anh3[ten(s,j)])return anh3[ten(s,j)];return NET.filter(x=>x[0]===s&&anh3[x+'-l']).map(x=>anh3[x+'-l'])[0]};
let cu='';const ve3=(p,k)=>{const w=hinh.clientWidth,h=hinh.clientHeight,r=Math.min(2,(devicePixelRatio||1)*tl()),u=(a,d)=>em?+(p>=a+d/2):muot(kep((p-a)/d)),m=[1,2,3,4].map(i=>u(i+.62,.2));
const L=[['a',25*u(.05,1),1-m[0]],['c',16*u(1.62,.6),m[0]*(1-m[1])],['b',17*u(2.62,.6),m[1]*(1-m[2])],['c',16+16*u(3.62,.6),m[2]*(1-m[3])],['d',17*u(4.62,.75),m[3]]].filter(x=>x[2]>0).map(([s,f,m])=>[lay(s,f),m,f]),S=Math.max(w/900,h/800),W=900*S,G=800*S,X=(w-W)/2,Y=(h-G)/2,yen=k>=0&&L.length===1&&L[0][2]===[25,16,17,32,17][k];
gc.forEach(e=>{e.classList.toggle('on',yen&&+e.dataset.k===k);e.style.left=X+W*e.dataset.x/100+'px';e.style.top=Y+G*e.dataset.y/100+'px'});
if(L.some(x=>!x[0]))return;const kh=[w,h,...L.map(x=>x[0].src+x[1])].join();if(kh===cu)return;cu=kh;
const cw=Math.round(w*r),chh=Math.round(h*r);if(o3.width!==cw||o3.height!==chh){o3.width=cw;o3.height=chh}
c3.setTransform(r,0,0,r,0,0);c3.clearRect(0,0,w,h);c3.imageSmoothingQuality='high';L.forEach(x=>{c3.globalAlpha=x[1];c3.drawImage(x[0],X,Y,W,G)});hinh.classList.add('san')};
const pos=el=>kep(-el.getBoundingClientRect().top/(el.getBoundingClientRect().height-cao()));
const M=$('.mo'),den=$('.den'),nh=$('.mat-tien'),dh=$('.dong-ho'),chu=$$('[data-chu] span'),row=$('.phim-hang'),vid=$$('.phim-hang .video-card');
const khung=()=>{dang=0;const vh=cao();
{const p=pos(H)*5.7,k=p<.72?-1:Math.min(4,Math.floor(p-.72));H.classList.toggle('b',k>=0);pn.forEach((e,j)=>{e.classList.toggle('on',j===k);e.classList.toggle('qua',j<k)});nc.forEach((e,j)=>e.classList.toggle('on',j===k));ve3(p,k)}
{const p=pos(M);M.style.setProperty('--q',muot(kep(p/.55)));M.style.setProperty('--t',kep((p-.5)/.25))}
{const p=hep()?kep((vh*.75-nh.getBoundingClientRect().top)/(vh*.6)):pos(den),d=muot(kep((p-.12)/.6)),g=990+Math.round(kep(p/.85)*9)*30;den.style.setProperty('--d',d);dh.textContent=(g/60|0)+':'+(g%60?'30':'00')}
{const n=chu.length;chu.forEach((e,i)=>e.classList.toggle('on',e.getBoundingClientRect().top<vh*(.82-.16*(i%7)/7)))}
};let dang=0;const goi=()=>{if(!dang)dang=requestAnimationFrame(khung)};addEventListener('scroll',goi,{passive:true});addEventListener('resize',goi);khung();
const cr=()=>{const c=innerWidth/tl()/2;vid.forEach(v=>{const x=v.offsetLeft-row.scrollLeft+v.offsetWidth/2;v.style.setProperty('--l',em?0:kep((x-c)/c,-1,1).toFixed(3))})};row.addEventListener('scroll',cr,{passive:true});addEventListener('resize',cr);cr();
nc.forEach((b,i)=>b.onclick=()=>scrollTo({top:scrollY+(H.getBoundingClientRect().top+(H.getBoundingClientRect().height-cao())*(i+(i>3?1.5:1.42))/5.7)*tl()/doz(),behavior:em?'auto':'smooth'}))
$$('.mui button').forEach(b=>b.onclick=()=>row.scrollBy({left:b.dataset.d*284,behavior:em?'auto':'smooth'}));
}
