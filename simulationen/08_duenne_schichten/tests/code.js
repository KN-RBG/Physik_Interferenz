const DEFAULT={d:.32,n0:1,n1:1.46,n2:1,lam:550,theta:20,lc:50,span:1,pattern:"Gleichmäßige Schicht",light:"Weißes Licht",coherence:"Kohärent"};
const PATTERNS=["Gleichmäßige Schicht","Dickenkeil","Dickenringe","Neigungsringe"],MODES=["Kohärent","Endliche Kohärenz","Inkohärent"];
const SPEC=[["d","Dicke <i>d</i> / µm",0,10,.01],["n0","Umgebung <i>n</i><sub>0</sub>",1,1.5,.01],["n1","Schicht <i>n</i><sub>1</sub>",1,2.5,.01],["n2","Substrat <i>n</i><sub>2</sub>",1,2.5,.01],["lam","<i>λ</i> / nm",380,780,1],["theta","<i>θ</i><sub>0</sub> / °",0,40,1],["lc","<i>L</i> / µm",.05,100,.05],["span","Δ<i>d</i> / µm",0,5,.05]];
let state={...DEFAULT};
function optical(n0,n1,n2,theta){let u=n0*Math.sin(theta*Math.PI/180);if(Math.abs(u)>=Math.min(n1,n2))throw Error("Totalreflexion außerhalb des Modells");let c0=Math.cos(theta*Math.PI/180),c1=Math.sqrt(1-(u/n1)**2),c2=Math.sqrt(1-(u/n2)**2),a=n0*c0,b=n1*c1,c=n2*c2;return[c1,c2,(a-b)/(a+b),(b-c)/(b+c)]}
function response(d,n0,n1,n2,lam,theta,lc=50,mode="Kohärent"){let[c1,c2,r01,r12]=optical(n0,n1,n2,theta),opd=2*n1*d*c1,ph=TAU*opd/(lam*.001),a=r01*r01,b=r12*r12,cr=Math.cos(ph),coh=(a+b+2*r01*r12*cr)/(1+a*b+2*r01*r12*cr),inc=a+(1-a)**2*b/(1-a*b),V=mode===MODES[0]?1:mode===MODES[2]?(opd===0?1:0):Math.exp(-((opd/lc)**2)),R=clamp(V*coh+(1-V)*inc,0,1);return[R,1-R,opd,V]}
function cmf(w){function g(mu,l,r){let z=(w-mu)*(w<mu?l:r);return Math.exp(-z*z/2)}return[1.056*g(599.8,.0264,.0323)+.362*g(442,.0624,.0374)-.065*g(501.1,.049,.0382),.821*g(568.8,.0213,.0247)+.286*g(530.9,.0613,.0322),1.217*g(437,.0845,.0278)+.681*g(459,.0385,.0725)]}
const WL=lin(380,780,801),CMF=WL.map(cmf),M=[[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]];
function mat(v){return M.map(row=>row.reduce((s,x,i)=>s+x*v[i],0))}
const WHITE=mat(CMF.reduce((a,b)=>a.map((v,i)=>v+b[i]),[0,0,0]));
function gamma(v){v=clamp(v,0,1);return v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055}
function rgbFromSpectrum(R){let xyz=[0,0,0];for(let j=0;j<R.length;j++)for(let i=0;i<3;i++)xyz[i]+=R[j]*CMF[j][i];return mat(xyz).map((v,i)=>gamma(v/WHITE[i]))}
function monoRGB(lam,R){let raw=mat(cmf(lam)).map(v=>Math.max(0,v)),ma=Math.max(1e-12,...raw);return raw.map(v=>gamma(R*v/ma))}
function patternPoint(d,theta,span,p,x,y){let rad=Math.min(1,Math.hypot(x,y));return p===PATTERNS[1]?[d+span*(x+1)/2,theta]:p===PATTERNS[2]?[d+span*rad**2,theta]:p===PATTERNS[3]?[d,theta*rad]:[d,theta]}
function change(k,v){state[k]=v;sync();request()}function sync(){for(let [k] of SPEC)syncOne(k,state[k]);for(let k of ["pattern","light","coherence"])$(k).value=state[k];disable("span",!PATTERNS.slice(1,3).includes(state.pattern));disable("lc",state.coherence!==MODES[1])}
controls(SPEC,change);for(let k of ["pattern","light","coherence"])$(k).onchange=()=>change(k,$(k).value);$("reset").onclick=()=>{state={...DEFAULT};$("msg").textContent="";sync();request()};
let raster=document.createElement("canvas");raster.width=raster.height=181;let rc=raster.getContext("2d"),im=rc.createImageData(181,181);
function render(){const{d,n0,n1,n2,lam,theta,lc,span,pattern:p,light,coherence:mode}=state,[R,T,opd,V]=response(d,n0,n1,n2,lam,theta,lc,mode),[c1,c2,r01,r12]=optical(n0,n1,n2,theta),theta1=Math.acos(c1)*180/Math.PI,theta2=Math.acos(c2)*180/Math.PI;
 $("readout").innerHTML="<i>R</i> = "+fmt(100*R,2)+" % · <i>T</i> = "+fmt(100*T,2)+" %<br>"+(d>0?"<i>θ</i><sub>1</sub> = "+fmt(theta1,1)+"° · ":"")+"<i>V</i> = "+fmt(V,3)+"<br>Δ<i>s</i><sub>opt</sub> = "+fmt(opd)+" µm";
 $("note").textContent=mode===MODES[1]?"Endliche Kohärenz: vereinfachtes Mischmodell aus kohärenter und inkohärenter Mehrstrahlinterferenz.":"Verlustfreie Mehrstrahlinterferenz, s-Polarisation. Farbkarte idealisiert.";
 $("sketch-title").textContent=d>0?"Strahlskizze · nicht maßstäblich":"Strahlskizze · direkte Grenzfläche";
 let pd=d>0&&Math.abs(r01*r12)>1e-14?(Number(r12<0)-Number(r01<0))*180:null;
 $("opd").innerHTML="Δ<i>s</i><sub>opt</sub> = 2<i>n</i><sub>1</sub><i>d</i> cos <i>θ</i><sub>1</sub> = "+fmt(opd)+" µm<br>"+(pd===null?"Kein wirksames Zweistrahlpaar":"Δ<i>φ</i> = "+fmt(360*opd/(lam*.001)+pd,1)+"°");
 let s=surface("sketch"),c=s.c,F=box(s,-2.5,5.6,-2.4,2.6,{equal:true,left:3,right:3,top:2,bottom:3});
 let t0=Math.tan(theta*Math.PI/180),t1=Math.tan(theta1*Math.PI/180),t2=Math.tan(theta2*Math.PI/180),H=d>0?Math.min(1,2.2/Math.max(2*t1,.001)):0,x0=-.6,x1=x0+H*t1,x2=x0+2*H*t1,sep=theta===0&&H>0?.1:0;
 c.fillStyle="#eef1f3";c.fillRect(F.L,F.Y(-H),F.W,F.Y(-2.4)-F.Y(-H));if(H>0){c.fillStyle="#dcecf2";c.fillRect(F.L,F.Y(0),F.W,F.Y(-H)-F.Y(0));line(c,F.L,F.Y(-H),F.L+F.W,F.Y(-H),INK)}line(c,F.L,F.Y(0),F.L+F.W,F.Y(0),INK);
 const ray=(a,b,col)=>arrow(c,F.X(a[0]),F.Y(a[1]),F.X(b[0]),F.Y(b[1]),col,2);
 ray([x0-1.6*t0,1.6],[x0,0],INK);let direct=(n0*Math.cos(theta*Math.PI/180)-n2*c2)/(n0*Math.cos(theta*Math.PI/180)+n2*c2),sr=H>0?r01:direct;
 if(Math.abs(sr)>1e-12)ray([x0-sep,0],[x0+1.2*t0-sep,1.2],BLUE);
 if(H>0){ray([x0,0],[x1,-H],GOLD);if(Math.abs(r12)>1e-12){ray([x1,-H],[x2,0],RED);ray([x2+sep,0],[x2+1.2*t0+sep,1.2],RED)}}
 let ext=Math.min(1.05,1.8/Math.max(t2,.1));ray([x1,-H],[x1+ext*t2,-H-ext],GREEN);line(c,F.X(x0),F.Y(0),F.X(x0),F.Y(1.45),MUTED,1,[2,3]);
 if(H>0){arrow(c,F.X(4.8),F.Y(0),F.X(4.8),F.Y(-H),INK,1);arrow(c,F.X(4.8),F.Y(-H),F.X(4.8),F.Y(0),INK,1);txt(c,F.X(4.95),F.Y(-H/2),"d",INK,12,"left",true)}
 let size=Math.min(12,F.W/34);for(let [yy,k,v] of [[2.1,"₀",n0],...(H>0?[[-H/2,"₁",n1]]:[]),[-1.85,"₂",n2]])txt(c,F.X(-2.2),F.Y(yy),"n"+k+" = "+fmt(v),INK,size,"left");let jump=r=>Math.abs(r)<1e-12?"—":r<0?"π":"0";
 txt(c,F.X(3),F.Y(1.95),(H>0?"Sprung 1: ":"Sprung: ")+jump(sr),BLUE,size,"left");if(H>0){txt(c,F.X(3),F.Y(1.5),"Sprung 2: "+jump(r12),RED,size,"left");txt(c,F.X(3),F.Y(1.05),"θ₁ = "+fmt(theta1,1)+"°",GOLD,size,"left")}txt(c,F.X(3),F.Y(-1.85),"Transmission",GREEN,size,"left");
 $("spec-title").innerHTML="Spektrum · <i>R</i> = "+fmt(100*R,2)+" % · <i>T</i> = "+fmt(100*T,2)+" %";
 s=surface("spectrum");c=s.c;let B=box(s,380,780,0,103,{left:39,right:9});grid(s,B,[400,480,560,640,720],[0,25,50,75,100],"λ / nm","R, T / %");let rr=WL.map(w=>response(d,n0,n1,n2,w,theta,lc,mode));path(c,B,WL.map((w,i)=>[w,rr[i][0]*100]),BLUE,2);path(c,B,WL.map((w,i)=>[w,rr[i][1]*100]),GREEN,1.6);line(c,B.X(lam),B.Y(0),B.X(lam),B.Y(103),RED,1,[4,3]);dot(c,B.X(lam),B.Y(R*100),4,RED);
 $("thick-title").innerHTML="Intensitätsanteile bei <i>λ</i> = "+fmt(lam,0)+" nm";$("v-legend").hidden=mode!==MODES[1];
 s=surface("thick");c=s.c;let dmax=Math.max(1,d*1.15,PATTERNS.slice(1,3).includes(p)?d+span:0),D=box(s,0,dmax,0,103),dd=lin(0,dmax,1600),dr=dd.map(v=>response(v,n0,n1,n2,lam,theta,lc,mode));grid(s,D,lin(0,dmax,5),[0,25,50,75,100],"d / µm","R, T / %");
 path(c,D,dd.map((v,i)=>[v,dr[i][0]*100]),BLUE,1.7);path(c,D,dd.map((v,i)=>[v,dr[i][1]*100]),GREEN,1.4);if(mode===MODES[1])path(c,D,dd.map((v,i)=>[v,dr[i][3]*100]),GOLD,1.2,[4,3]);line(c,D.X(d),D.Y(0),D.X(d),D.Y(103),RED,1,[4,3]);dot(c,D.X(d),D.Y(R*100),4,RED);
 $("screen-title").textContent="Reflexionsfarbe · "+p;$("screenNote").textContent=(p===PATTERNS[3]?"Mitte: 0° · Rand: "+fmt(theta)+"°":PATTERNS.slice(1,3).includes(p)?"Dicke "+fmt(d)+"…"+fmt(d+span)+" µm":"Gleichmäßige Dicke "+fmt(d)+" µm")+" · idealisiert";
 let rgb=[],N=p===PATTERNS[0]?1:512;for(let j=0;j<N;j++){let v=N===1?0:j/(N-1),di=PATTERNS.slice(1,3).includes(p)?d+span*v:d,A=p===PATTERNS[3]?theta*v:theta;if(light==="Weißes Licht")rgb.push(rgbFromSpectrum(WL.map(w=>response(di,n0,n1,n2,w,A,lc,mode)[0])));else rgb.push(monoRGB(lam,response(di,n0,n1,n2,lam,A,lc,mode)[0]))}
 let k=0;for(let j=0;j<181;j++){let y=1-2*j/180;for(let i=0;i<181;i++){let x=-1+2*i/180,rad=Math.hypot(x,y),q=p===PATTERNS[1]?(x+1)/2:p===PATTERNS[2]?Math.min(rad,1)**2:p===PATTERNS[3]?Math.min(rad,1):0,co=PATTERNS.slice(2).includes(p)&&rad>1?[0,0,0]:rgb[Math.round(q*(N-1))];for(let v of co)im.data[k++]=Math.round(255*v);im.data[k++]=255}}rc.putImageData(im,0,0);s=surface("screen");let size2=Math.min(s.w,s.h);s.c.drawImage(raster,(s.w-size2)/2,(s.h-size2)/2,size2,size2)
}
window.IF08={optical,response,cmf,rgbFromSpectrum,monoRGB,patternPoint,WL,readState:()=>({...state})};sync();request();
