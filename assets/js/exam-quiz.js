(function(){
'use strict';
var root=document.getElementById('exam-quiz'); if(!root) return;
var I=JSON.parse(root.getAttribute('data-i18n')||'{}'), L=I.lang||'en', DATA=null, S=null, timerId=null;
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
function fmt(sec){var m=Math.floor(sec/60),s=sec%60;return (m<10?'0':'')+m+':'+(s<10?'0':'')+s;}
function stop(){if(timerId){clearInterval(timerId);timerId=null;}}
function menu(){
  stop();
  var topics=DATA.topics, opts='<option value="all">'+esc(I.all)+'</option>';
  Object.keys(topics).forEach(function(k){opts+='<option value="'+k+'">'+esc(topics[k][L])+'</option>';});
  root.innerHTML='<p class="note">'+esc(I.practice)+' · '+DATA.questions.length+' '+esc(I.questions)+'</p>'+
   '<div class="bar"><label>'+esc(I.topic)+': <select id="eq-topic">'+opts+'</select></label>'+
   '<label><input type="checkbox" id="eq-timer"> '+esc(I.timer)+'</label>'+
   (L==='el'?'':'<label><input type="checkbox" id="eq-tr" checked> '+esc(I.translation)+'</label>')+'</div>'+
   '<p><button class="go" id="eq-start">'+esc(I.start)+'</button></p>';
  var m=location.search.match(/[?&]topic=([a-z]+)/); if(m&&topics[m[1]]) document.getElementById('eq-topic').value=m[1];
  document.getElementById('eq-start').onclick=function(){
    var topic=document.getElementById('eq-topic').value, pool=DATA.questions.filter(function(q){return topic==='all'||q.t===topic;});
    var n=Math.min(DATA.count,pool.length), picked=shuffle(pool).slice(0,n);
    S={qs:picked.map(function(q){var order=shuffle(q.o.map(function(_,i){return i;}));return {q:q,order:order,pick:null};}),i:0,
       timer:document.getElementById('eq-timer').checked, tr:(L!=='el'&&document.getElementById('eq-tr').checked), left:DATA.minutes*60};
    if(S.timer){timerId=setInterval(function(){S.left--;var t=document.getElementById('eq-time');if(t)t.textContent=I.left+' '+fmt(Math.max(S.left,0));if(S.left<=0){stop();finish(true);}},1000);}
    show();
  };
}
function show(){
  var it=S.qs[S.i], q=it.q, h='';
  h+='<div class="prog"><i style="width:'+Math.round((S.i)/S.qs.length*100)+'%"></i></div>';
  h+='<div class="bar"><b>'+(S.i+1)+' '+esc(I.of)+' '+S.qs.length+'</b>'+(S.timer?'<span class="timer" id="eq-time">'+esc(I.left)+' '+fmt(Math.max(S.left,0))+'</span>':'')+'</div>';
  h+='<div class="qbox"><p class="qtext" lang="el">'+esc(q.q.el)+'</p>'+(S.tr?'<p class="qtr">'+esc(q.q[L])+'</p>':'');
  it.order.forEach(function(oi,pos){var o=q.o[oi];h+='<button type="button" class="opt" data-pos="'+pos+'" aria-pressed="'+(it.pick===pos)+'"><span lang="el">'+String.fromCharCode(65+pos)+'. '+esc(o.el)+'</span>'+(S.tr?'<small>'+esc(o[L])+'</small>':'')+'</button>';});
  h+='</div><div class="bar">'+(S.i>0?'<button class="go sec" id="eq-prev">'+esc(I.prev)+'</button>':'')+
     (S.i<S.qs.length-1?'<button class="go" id="eq-next">'+esc(I.next)+'</button>':'<button class="go" id="eq-fin">'+esc(I.finish)+'</button>')+'</div>';
  root.innerHTML=h;
  Array.prototype.forEach.call(root.querySelectorAll('.opt'),function(b){b.onclick=function(){it.pick=+b.getAttribute('data-pos');show();};});
  var n=document.getElementById('eq-next'),p=document.getElementById('eq-prev'),f=document.getElementById('eq-fin');
  if(n)n.onclick=function(){S.i++;show();}; if(p)p.onclick=function(){S.i--;show();};
  if(f)f.onclick=function(){var un=S.qs.filter(function(x){return x.pick===null;}).length; if(un&&!confirm(I.unanswered))return; finish(false);};
}
function finish(timeUp){
  stop();
  var ok=0; S.qs.forEach(function(x){if(x.pick!==null&&x.order[x.pick]===x.q.a)ok++;});
  var n=S.qs.length, pct=Math.round(ok/n*100), full=(n===DATA.count);
  var verdict=!full?'':(ok>=DATA.pass_citizenship?'<span class="good">'+esc(I.pass_c)+'</span>':ok>=DATA.pass_residence?'<span class="good">'+esc(I.pass_r)+'</span>':'<span class="bad">'+esc(I.fail)+'</span>');
  var h='<h2>'+esc(I.result)+'</h2>'+(timeUp?'<p class="bad">'+esc(I.time_up)+'</p>':'')+'<p class="res">'+esc(I.score)+' '+ok+' '+esc(I.of)+' '+n+' ('+pct+'%)</p><p>'+verdict+'</p>'+
    '<p><button class="go" id="eq-again">'+esc(I.again)+'</button></p><h2>'+esc(I.review)+'</h2>';
  S.qs.forEach(function(x,idx){
    var q=x.q, right=q.o[q.a], good=(x.pick!==null&&x.order[x.pick]===q.a), mine=x.pick===null?null:q.o[x.order[x.pick]];
    var src=q.s.map(function(k){var s=DATA.sources[k];return s?'<a href="'+esc(s[1])+'" target="_blank" rel="noopener">'+esc(s[0])+'</a>':'';}).join('; ');
    h+='<div class="rv '+(good?'c':'w')+'"><p><b>'+(idx+1)+'. </b><span lang="el">'+esc(q.q.el)+'</span>'+(L==='el'?'':'<br><span class="qtr">'+esc(q.q[L])+'</span>')+'</p>'+
      '<p>'+(good?'<span class="good">'+esc(I.correct)+'</span>':'<span class="bad">'+esc(I.wrong)+'</span>')+' · '+esc(I.yours)+': '+(mine?esc(mine.el)+(L==='el'?'':' ('+esc(mine[L])+')'):esc(I.skipped))+'</p>'+
      (good?'':'<p>'+esc(I.right)+': <b>'+esc(right.el)+'</b>'+(L==='el'?'':' ('+esc(right[L])+')')+'</p>')+
      '<p class="why"><b>'+esc(I.why)+':</b> '+esc(q.x[L])+'</p><p class="srcline">'+src+'</p></div>';
  });
  root.innerHTML=h; document.getElementById('eq-again').onclick=menu; root.scrollIntoView({behavior:'smooth',block:'start'});
}
fetch(root.getAttribute('data-src')).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(d){DATA=d;menu();}).catch(function(){root.innerHTML='<p class="bad">'+esc(I.error)+'</p>';});
})();
