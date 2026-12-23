const DEFAULT={d:2,x:1.4,y:1.7,r:2.5,phi:55,speed:1,mode:"Frei",running:false};
const SPEC=[["d","Abstand <i>d</i> / m",0,4,.05],["x","<i>x</i> / m",-4,4,.05],["y","<i>y</i> / m",-3,3,.05],["r","Kreisradius <i>r</i> / m",.1,2.8,.05],["phi","Winkel <i>φ</i> / °",-180,180,1],["speed","Tempo ×",.25,2,.25]];
let state={...DEFAULT},last=performance.now(),fieldBox;
function geometry(d,x,y){let s1=Math.hypot(x+d/2,y),s2=Math.hypot(x-d/2,y);return[s1,s2,s1+s2?-2*d*x/(s1+s2):0]}
function equality(d,x,y){if(d===0)return"coincident";if(y===0&&x<=-d/2)return"left";if(y===0&&x>=d/2)return"right";if(x===0)return"bisector";return"interior"}
function circlePoint(r,phi){let a=phi*Math.PI/180,x=r*Math.cos(a),y=r*Math.sin(a);return[Math.abs(x)<1e-14?0:x,Math.abs(y)<1e-14?0:y]}
function preset(d,k){return {bisector:[0,1.8],between:[d/4,0],left:[-d/2-1.3,0],right:[d/2+1.3,0]}[k]}
function point(x,y){state.x=x;state.y=y}function updateCircle(){point(...circlePoint(state.r,state.phi))}
function pause(){state.running=false}
function modeChange(v){pause();state.mode=v;if(v==="Kreisbahn")updateCircle();sync();request()}
function sync(){for(let [k] of SPEC)syncOne(k,state[k]);let c=state.mode==="Kreisbahn";for(let k of ["x","y","r","phi","speed"])disable(k,["r","phi","speed"].includes(k)!==c);document.querySelectorAll('[name=mode]').forEach(e=>e.checked=e.value===state.mode);$("play").textContent=state.running?"Pause":"Start Kreisfahrt"}
function change(k,v){state[k]=v;if((k==="r"||k==="phi")&&state.mode==="Kreisbahn")updateCircle();if(k==="phi")pause();sync();request()}
controls(SPEC,change);document.querySelectorAll('[name=mode]').forEach(e=>e.onchange=()=>modeChange(e.value));for(let k of ["bisector","between","left","right"])$(k).onclick=()=>{modeChange("Frei");point(...preset(state.d,k));sync();request()};
$("play").onclick=()=>{if(state.running)pause();else{if(state.mode!=="Kreisbahn")modeChange("Kreisbahn");state.running=true;last=performance.now()}sync();request()};$("reset").onclick=()=>{state={...DEFAULT};$("msg").textContent="";sync();request()};
pointer($("field"),()=>fieldBox,(x,y)=>{if(state.mode!=="Frei")modeChange("Frei");x=clamp(x,-4,4);y=clamp(y,-3,3);point(Math.abs(x)<.025?0:x,Math.abs(y)<.025?0:y);sync();request()});
function render(){let{d,x,y,r,mode}=state,[s1,s2,delta]=geometry(d,x,y),kind=equality(d,x,y);
 $("readout").innerHTML="<i>s</i><sub>1</sub> = "+fmt(s1)+" m · <i>s</i><sub>2</sub> = "+fmt(s2)+" m<br>|<i>δ</i>| = "+fmt(Math.abs(delta))+" m";
 $("delta").innerHTML="<i>δ</i> = <i>s</i><sub>2</sub> − <i>s</i><sub>1</sub> = "+fmt(delta)+" m";
 $("explanation").textContent={coincident:"Quellen fallen zusammen: überall gilt δ = 0 = d.",left:"Linke Verlängerung: maximaler Gangunterschied +d.",right:"Rechte Verlängerung: maximaler Betrag, δ = −d.",bisector:"Mittelsenkrechte: beide Wege gleich lang.",interior:"Hier ist der Betrag kleiner als d."}[kind];
 $("explanation").style.color=["left","right","coincident"].includes(kind)?GREEN:INK;$("equality").textContent=d>0?"Gleichheit nur auf den äußeren Halbgeraden (einschl. Quellen).":"Sonderfall: d = 0.";$("circleNote").textContent=mode==="Kreisbahn"?"Kreisfahrt gegen Uhrzeigersinn":"";
 let s=surface("field"),c=s.c,F=box(s,-4.15,4.15,-3.15,3.15,{equal:true});fieldBox=F;grid(s,F,[-3,-1.5,0,1.5,3],[-3,-1.5,0,1.5,3],"x / m","y / m");line(c,F.X(0),F.Y(-3.15),F.X(0),F.Y(3.15),GRID,1,[3,3]);if(d>0){path(c,F,[[-4,0],[-d/2,0]],GREEN,2,[7,5]);path(c,F,[[d/2,0],[4,0]],GREEN,2,[7,5]);path(c,F,[[-d/2,0],[d/2,0]],INK,1.6)}
 if(mode==="Kreisbahn"){path(c,F,lin(0,TAU,180).map(a=>[r*Math.cos(a),r*Math.sin(a)]),GOLD,1.5,[2,4]);path(c,F,[[0,0],[x,y]],GOLD,1,[2,4])}
 for(let [i,sx,col,dash,lw] of [[1,-d/2,BLUE,[],3.5],[2,d/2,RED,[6,4],2]]){path(c,F,[[sx,0],[x,y]],col,lw,dash);txt(c,F.X((sx+x)/2),F.Y(y/2)+(i===1?-11:(Math.abs(y)<.35||d===0?-27:16)),"s"+(i===1?"₁":"₂"),col,13,"center",true);dot(c,F.X(sx),F.Y(0),5,col,"white");txt(c,F.X(sx)+(i===1?-10:10),F.Y(0)+18,"S"+(i===1?"₁":"₂"),col,13,"center",true)}
 if(d>0){arrow(c,F.X(-d/2),F.Y(-.55),F.X(d/2),F.Y(-.55),INK,1.4);arrow(c,F.X(d/2),F.Y(-.55),F.X(-d/2),F.Y(-.55),INK,1.4);txt(c,F.X(0),F.Y(-.55)+14,"d = "+fmt(d)+" m",INK,12)}
 dot(c,F.X(x),F.Y(y),5,"white",INK);txt(c,F.X(x)+(x>3.5?-10:9),F.Y(y)+(y>2.6?10:-10),"P",INK,13,x>3.5?"right":"left",true);
 s=surface("bars");c=s.c;let max=Math.max(1,s1,s2,d),B=box(s,0,max*1.35,-.75,2.05,{left:32,right:10,bottom:32}),xt=lin(0,max*1.2,5);grid(s,B,xt,[],"Weglänge s / m","");for(let [v,h,col,label] of [[s1,1.3,BLUE,"s₁"],[s2,.5,RED,"s₂"]]){c.fillStyle=col;c.fillRect(B.X(0),B.Y(h+.14),B.X(v)-B.X(0),B.Y(h-.14)-B.Y(h+.14));txt(c,B.L-7,B.Y(h),label,col,12,"right",true);txt(c,B.X(v)+5,B.Y(h),fmt(v)+" m",col,11,"left")}let lo=Math.min(s1,s2),hi=Math.max(s1,s2);if(hi-lo>1e-12){line(c,B.X(lo),B.Y(.3),B.X(lo),B.Y(-.05),GOLD,1,[2,3]);line(c,B.X(hi),B.Y(.3),B.X(hi),B.Y(-.05),GOLD,1,[2,3]);arrow(c,B.X(lo),B.Y(-.05),B.X(hi),B.Y(-.05),GOLD,1.4);arrow(c,B.X(hi),B.Y(-.05),B.X(lo),B.Y(-.05),GOLD,1.4)}txt(c,B.L+B.W/2,B.Y(-.38),"|δ| = "+fmt(Math.abs(delta))+" m",GOLD,13);
 s=surface("bound");c=s.c;let Y=s.h*.47,L=18,R=s.w-18;if(d>0){line(c,L,Y,R,Y,GRID,9);line(c,L,Y,R,Y,INK);for(let [u,lab] of [[0,"−d"],[.5,"0"],[1,"+d"]]){let X=L+(R-L)*u;line(c,X,Y-6,X,Y+6,INK);txt(c,X,Y+20,lab,INK,12)}dot(c,L+(R-L)*(clamp(delta/d,-1,1)+1)/2,Y,7,["left","right"].includes(kind)?GREEN:GOLD)}else{dot(c,s.w/2,Y,7,GREEN);txt(c,s.w/2,Y+20,"0")}
}
function tick(now){if(state.running){state.phi=((state.phi+(now-last)*.09*state.speed+180)%360+360)%360-180;updateCircle();sync();request()}last=now;requestAnimationFrame(tick)}
window.IF13={geometry,equality,circlePoint,preset,readState:()=>({...state}),getBox:()=>({...fieldBox,X:undefined,Y:undefined,invX:undefined,invY:undefined})};sync();request();requestAnimationFrame(tick);
