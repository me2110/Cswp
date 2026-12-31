/* The turning coilover of the intro, in plain WebGL 2. build.py puts the mesh from coilover-mesh.json in and writes /coilover.js.
   Lengths are mm along the axis z, open end of the cylinder at 0. G is how far the rod group has moved into the cylinder.
   The reflections are computed: a studio of soft boxes, and the ray of each pixel tested against the spring, the cylinder and the rod. */
window.COILOVER=box=>{
const M=/*MESH*/null,cv=document.createElement('canvas'),gl=cv.getContext('webgl2',{alpha:true,antialias:true});if(!gl)return false;
const COMMON=`#version 300 es
precision highp float;uniform mat3 R;uniform vec3 C;uniform float G;uniform vec2 K;
const float PI=3.14159265;const float SEAT=-126.5,NUT=134.;
float len(){return NUT-SEAT-G-8.6;}
float base(){return SEAT+G+4.3;}
// centerline of the spring: height at t turns, 0 to 1 of the length, with closed ends. 10.5 turns
float rise(float t){return (t<.5?14.*t:t<10.?28.*t-7.:273.+14.*(t-10.))/280.;}
float turn(float h){h*=280.;return h<7.?h/14.:h<273.?(h+7.)/28.:10.+(h-273.)/14.;}
vec4 proj(vec3 w){float d=1500.-w.z;return vec4(w.xy*K*1500.,(-w.z/900.)*d,d);}
`,VS=COMMON+`in vec3 p;in vec4 n;out vec3 L,N,W;flat out int id;
void main(){id=int(n.w+.5);L=p*.01;if(id==1||id==2||id==4)L.z+=G;N=n.xyz;W=R*(L-C);gl_Position=proj(W);}`,
VG=COMMON+`in vec3 a;out vec3 L,N,W;flat out int id;
void main(){id=5;float t=a.x,th=2.*PI*t,s=(rise(min(t+.02,10.5))-rise(max(t-.02,0.)))*len()/(min(t+.02,10.5)-max(t-.02,0.));
vec3 r=vec3(cos(th),sin(th),0.),T=normalize(vec3(-36.3*sin(th),36.3*cos(th),s/(2.*PI))),B=cross(T,r);N=a.z<.5?T*sign(t-5.):r*cos(a.y)+B*sin(a.y);
L=r*36.3+vec3(0,0,base()+rise(t)*len())+(r*cos(a.y)+B*sin(a.y))*4.25*step(.25,a.z);W=R*(L-C);gl_Position=proj(W);}`,
FS=COMMON+`in vec3 L,N,W;flat in int id;out vec4 o;
float soft(vec3 d,vec3 c,vec3 u,vec2 s,float b){vec3 v=normalize(cross(c,u));u=cross(v,c);float z=dot(d,c);vec2 q=abs(vec2(dot(d,v),dot(d,u))/max(z,.05))-s;vec2 e=smoothstep(b,-b,q);return z>0.?e.x*e.y:0.;}
// the studio: a gray room, a white floor, one large soft box above, a tall strip on each side
vec3 studio(vec3 d,float r){float b=.05+r*1.1;vec3 c=mix(vec3(.62,.64,.67),vec3(.16,.18,.215),smoothstep(-.25-b,.05+b,d.y));c=mix(c,vec3(.42,.45,.5),smoothstep(.3,1.,d.y));
c+=vec3(3.4,3.45,3.5)*soft(d,normalize(vec3(-.25,1.,.35)),vec3(0,0,1),vec2(.75,.38),b);c+=vec3(3.1,3.2,3.4)*soft(d,normalize(vec3(-1.,.22,.42)),vec3(0,1,0),vec2(.2,.9),b);c+=vec3(1.9,1.85,1.75)*soft(d,normalize(vec3(1.,.12,.3)),vec3(0,1,0),vec2(.3,.7),b);
return c+vec3(.9)*soft(d,normalize(vec3(.3,.35,1.)),vec3(0,1,0),vec2(.13,.5),b);}
// distance in mm from a point of the spring's cylinder to the nearest coil
float coil(vec3 q){float h=(q.z-base())/len();if(h<-.03||h>1.03)return 99.;float t=turn(clamp(h,0.,1.)),d=fract(t-atan(q.y,q.x)/(2.*PI)+.5)-.5;return abs(d)*len()*.1*.97;}
float hit(vec3 o,vec3 d,float r){float a=dot(d.xy,d.xy),b=dot(o.xy,d.xy),c=dot(o.xy,o.xy)-r*r,q=b*b-a*c;if(q<0.||a<1e-5)return -1.;return c<0.?(-b+sqrt(q))/a:(-b-sqrt(q))/a;}
vec3 seen(vec3 l,vec3 dl,float r){vec3 dw=R*dl,c=studio(dw,r);
if(id<2&&length(l.xy)<32.){float t=hit(l,dl,36.3);if(t>0.){vec3 q=l+dl*t;float k=smoothstep(5.2+6.*r,3.4-2.*r,coil(q));c=mix(c,vec3(.62,.63,.63)*(.35+.6*max(0.,(R*normalize(vec3(-q.xy,0.))).y*.5+.5)),k);}}
if(id==5){float t=hit(l,dl,27.);if(t>.5&&(l+dl*t).z>0.&&(l+dl*t).z<180.){vec3 n=R*normalize(vec3((l+dl*t).xy,0.));c=vec3(.05,.13,.27)*(.5+1.6*max(n.y,0.));}else{t=hit(l,dl,7.5);if(t>.5&&(l+dl*t).z<0.)c=mix(c,vec3(.45),.7);}}
return c;}
void main(){vec3 n=normalize(N),ns=n;float rad=length(L.xy);
vec3 b;float m,r,coat;
if(id==0){b=vec3(.035,.13,.30);m=.8;r=.2;coat=1.;}else if(id==1){b=vec3(.80,.81,.83);m=1.;r=.04;coat=0.;}else if(id==2){b=vec3(.62,.64,.67);m=1.;r=.2;coat=0.;}
else if(id==3){b=vec3(.48,.022,.018);m=.7;r=.22;coat=1.;}else if(id==4){b=vec3(.05,.055,.065);m=.4;r=.3;coat=.6;}else{b=vec3(.72,.72,.70);m=.15;r=.3;coat=1.;}
if(id==0&&rad>24.5&&L.z>3.&&L.z<168.){float f=L.z/3.-atan(L.y,L.x)/(2.*PI),w=min(fwidth(f),fwidth(f+.001));vec2 g=vec2(fract(f));float a=smoothstep(.02,.08,min(L.z-3.,168.-L.z)*.1)*clamp(1.35-w*2.,0.,1.);n=normalize(n+vec3(0,0,1)*a*.3*sin(g.x*2.*PI));b*=1.-.3*a*smoothstep(.2,-1.,cos(g.x*2.*PI));}
vec3 vw=normalize(vec3(0,0,1500.)-W),v=vw*R;float nv=max(dot(n,v),.02);vec3 rl=reflect(-v,n),nw=R*n;
float ao=1.;if(id<2&&rad<32.){float d=coil(vec3(normalize(L.xy)*36.3,L.z));ao=1.-.5*exp(-d*d/60.);}if(id==1&&L.z>-6.)ao*=.25;if(id==5)ao=.62+.38*smoothstep(-1.,.3,dot(n.xy,normalize(L.xy)));
vec3 f0=mix(vec3(.04),b,m);vec4 q=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a4=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;vec2 ab=vec2(-1.04,1.04)*a4+q.zw;
vec3 dif=mix(vec3(.50,.51,.53),vec3(1.05,1.07,1.1),smoothstep(-1.,1.,nw.y))+.35*max(dot(nw,normalize(vec3(-.8,.3,.5))),0.);
vec3 c=b*(1.-m)*dif*ao*.92+seen(L,rl,r)*(f0*ab.x+ab.y)*mix(ao,1.,.35);
float ng=max(dot(ns,v),.02),fr=.075+.925*pow(1.-ng,5.);c=mix(c,seen(L,reflect(-v,ns),.02),coat*fr*.9);
c*=1.05;c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);}`,
// soft shadow on the floor, under the axis of the part
VF=COMMON+`uniform float Y;in vec2 p;out vec2 q;void main(){q=p*vec2(420.,300.);gl_Position=proj(vec3(q.x,Y+sin(.2)*-q.y*1.,cos(.2)*q.y));}`,
FF=COMMON+`uniform vec3 A,B;in vec2 q;out vec4 o;void main(){float s=0.;for(int i=0;i<14;i++){vec3 c=mix(A,B,(float(i)+.5)/14.);float w=30.+.17*c.y;vec2 d=q-c.xz;s+=exp(-dot(d,d)/(w*w))*.36*900./(w*w);}o=vec4(0.,0.,0.,.34*(1.-exp(-s)));}`;
const prog=(v,f)=>{const g=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS)){console.error(gl.getShaderInfoLog(h));return null}gl.attachShader(g,h)}gl.linkProgram(g);if(!gl.getProgramParameter(g,gl.LINK_STATUS)){console.error(gl.getProgramInfoLog(g));return null}
 const u={};for(const k of ['R','C','G','K','Y','A','B'])u[k]=gl.getUniformLocation(g,k);return{g,u}};
const P=[prog(VS,FS),prog(VG,FS),prog(VF,FF)];if(P.includes(null))return false;
const bin=s=>Uint8Array.from(atob(s),c=>c.charCodeAt()).buffer,vao=(p,l,ix)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);for(const [k,d,n,t] of l){const b=gl.createBuffer(),i=gl.getAttribLocation(p.g,k);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,t,false,0,0)}
 if(ix){gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW)}return v};
const ix=new Uint16Array(bin(M.i)),body=vao(P[0],[['p',new Int16Array(bin(M.p)),3,gl.SHORT],['n',new Int8Array(bin(M.n)),4,gl.BYTE]],ix);
// the spring: rings of 14 along 10.5 turns, and a flat cap on each end
const a=[],si=[],n=504,m=14;for(let i=0;i<=n;i++)for(let j=0;j<=m;j++)a.push(10.5*i/n,2*Math.PI*j/m,1);
for(let i=0;i<n;i++)for(let j=0;j<m;j++){const k=i*(m+1)+j;si.push(k,k+1,k+m+1,k+1,k+m+2,k+m+1)}
for(const t of [0,10.5]){const c=a.length/3;a.push(t,0,0);for(let j=0;j<=m;j++)a.push(t,2*Math.PI*j/m,.4);for(let j=1;j<=m;j++)si.push(c,c+j,c+j+1)}
const spring=vao(P[1],[['a',new Float32Array(a),3,gl.FLOAT]],new Uint16Array(si)),floor=vao(P[2],[['p',new Float32Array([-1,-1,1,-1,-1,1,1,1]),2,gl.FLOAT]]);
const mul=(a,b)=>{const o=[];for(let c=0;c<3;c++)for(let r=0;r<3;r++)o.push(a[r]*b[c*3]+a[3+r]*b[c*3+1]+a[6+r]*b[c*3+2]);return o},rx=t=>{const c=Math.cos(t),s=Math.sin(t);return[1,0,0,0,c,s,0,-s,c]},ry=t=>{const c=Math.cos(t),s=Math.sin(t);return[c,0,-s,0,1,0,s,0,c]},rz=t=>{const c=Math.cos(t),s=Math.sin(t);return[c,s,0,-s,c,0,0,0,1]};
const TILT=1.0,LOW=.2;           // lean of the coilover from vertical and height of the camera, in radians
function draw(t){const w=box.clientWidth,h=box.clientHeight,k=Math.min(2,devicePixelRatio||1);if(!w||!h)return;if(cv.width!==Math.round(w*k)||cv.height!==Math.round(h*k)){cv.width=Math.round(w*k);cv.height=Math.round(h*k)}
 const G=26-26*Math.cos(t*2*Math.PI/9),yaw=-.5+t*2*Math.PI/36,C=[0,0,13+G/2],turn=mul(ry(yaw),mul(rz(TILT),rx(-Math.PI/2))),R=mul(rx(LOW),turn);
 // the part turns inside a cylinder: fit that in the box
 const half=199,X=half*Math.sin(TILT)+34,Yh=half*Math.cos(TILT)*Math.cos(LOW)+44+half*Math.sin(TILT)*Math.sin(LOW),s=Math.min(w/2/X,h/2/(Yh+10)),K=[s*2/w,s*2/h];
 const Y=-(half*Math.cos(TILT)+30),e=z=>{const q=[turn[6]*z,turn[7]*z,turn[8]*z];return[q[0],q[1]-Y,q[2]]};
 gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const use=p=>{gl.useProgram(p.g);const u=p.u;gl.uniformMatrix3fv(u.R,false,R);gl.uniform3fv(u.C,C);gl.uniform1f(u.G,G);gl.uniform2fv(u.K,K);return u};
 let u=use(P[2]);gl.uniform1f(u.Y,Y*Math.cos(LOW));gl.uniform3fv(u.A,e(-199+G/2));gl.uniform3fv(u.B,e(199-G/2));gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.bindVertexArray(floor);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
 gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);use(P[0]);gl.bindVertexArray(body);gl.drawElements(gl.TRIANGLES,ix.length,gl.UNSIGNED_SHORT,0);use(P[1]);gl.bindVertexArray(spring);gl.drawElements(gl.TRIANGLES,si.length,gl.UNSIGNED_SHORT,0)}
// runs only while it is on the screen. A person can pause it, and reduced motion starts it paused
let t=0,was=0,see=true,go=!matchMedia('(prefers-reduced-motion:reduce)').matches,q=0;const bt=box.querySelector('button');
const tick=now=>{q=0;if(!cv.isConnected){io.disconnect();ro.disconnect();gl.getExtension('WEBGL_lose_context')?.loseContext();return}if(was)t+=Math.min(.05,(now-was)/1000);was=now;draw(t);if(go&&see)q=requestAnimationFrame(tick)};
const wake=()=>{was=0;if(!q)q=requestAnimationFrame(tick)},say=()=>{bt.setAttribute('aria-label',go?'Pause the animation':'Play the animation');bt.dataset.go=go?1:0};
const io=new IntersectionObserver(l=>{see=l[l.length-1].isIntersecting;if(see)wake()}),ro=new ResizeObserver(()=>wake());
box.prepend(cv);io.observe(box);ro.observe(box);bt.hidden=false;bt.onclick=()=>{go=!go;say();wake()};say();cv.addEventListener('webglcontextlost',()=>box.classList.remove('live'));box.classList.add('live');box.at=s=>{go=false;t=s;draw(t)};return true};
