const fs=require('fs');const html=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');
const src=html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1];
const m={exports:{}};new Function('module',src)(m);const E=m.exports;
// evaluator sanity
const ev=s=>E.evaluate(s.split(' '));
console.log(E.handName(ev('As Ks Qs Js Ts 2d 3c')),E.handName(ev('Ah 2s 3d 4c 5h 9d Kc')),E.handName(ev('Ah Ad As Kc Kd Qh Qs')),E.handName(ev('2h 2d 5s 5c 9h 9d Ac')),ev('2h 2d 5s 5c 9h 9d Ac'));
let hands=0,bad=0;
for(let g=0;g<300;g++){
  const n=2+Math.floor(Math.random()*7);const G=E.create({sb:10,bb:20,stack:[200,2000,570][g%3],timer:0});
  for(let i=0;i<n;i++)E.addPlayer(G,'p'+i,'P'+i,true);
  const total=()=>G.players.reduce((s,p)=>s+p.stack,0)+ (G.phase==='showdown'||G.phase==='lobby'?0:E.potOf(G));
  const T=n*G.cfg.stack;
  for(let h=0;h<60;h++){
    if(!E.startHand(G))break;hands++;let guard=0;
    while(G.phase!=='showdown'&&guard++<500){
      if(G.runout){E.tick(G);continue}
      const p=E.P(G,G.turn);if(!p){bad++;console.log('no turn',G.phase);break}
      let mv=E.botMove(G,p);if(Math.random()<.15)mv={type:'raise',amt:Math.random()<.5?1e9:G.currentBet+G.minRaise};
      if(!E.act(G,p.pid,mv.type,mv.amt)){bad++;console.log('rejected',mv);E.act(G,p.pid,'fold')}
      if(total()!==T){bad++;console.log('chips mid',total(),T)}
    }
    if(guard>=500){bad++;console.log('stuck')}
    if(G.players.reduce((s,p)=>s+p.stack,0)!==T){bad++;console.log('chips end')}
    if(G.players.some(p=>p.stack<0))bad++;
  }
}
console.log('hands',hands,'bad',bad);
if(bad){process.exit(1)}
