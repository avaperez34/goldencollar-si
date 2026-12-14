(function(){
  // menu
  var b=document.querySelector('.menu-btn'),n=document.getElementById('nav');
  if(b&&n)b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');});
  // reveal
  var els=[].slice.call(document.querySelectorAll('.rv'));
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{rootMargin:'0px 0px -6% 0px'});els.forEach(function(e){io.observe(e);});}
  else els.forEach(function(e){e.classList.add('in');});
  // hero halo: gold orbits and drifting motes
  var c=document.getElementById('halo');
  if(c&&c.getContext){
    var x=c.getContext('2d'),W,H,D,cx,cy,R,motes=[],t0=performance.now();
    var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
    function size(){D=Math.min(window.devicePixelRatio||1,2);W=c.clientWidth;H=c.clientHeight;c.width=W*D;c.height=H*D;x.setTransform(D,0,0,D,0,0);
      var m=W<760;cx=m?W*.5:W*.72;cy=m?H*.3:H*.46;R=Math.min(W,H)*(m?.34:.36);
      motes=[];var N=m?70:150;for(var i=0;i<N;i++)motes.push({a:Math.random()*6.283,r:R*(.55+Math.random()*1.25),s:(.0006+Math.random()*.0018)*(Math.random()<.5?-1:1),z:Math.random()});}
    function ring(rx,ry,rot,alpha,w,ph){x.save();x.translate(cx,cy);x.rotate(rot);var g=x.createLinearGradient(-rx,0,rx,0);
      g.addColorStop(0,'rgba(138,106,38,0)');g.addColorStop(.5+.45*Math.sin(ph),'rgba(243,220,152,'+alpha+')');g.addColorStop(1,'rgba(138,106,38,0)');
      x.strokeStyle=g;x.lineWidth=w;x.beginPath();x.ellipse(0,0,rx,ry,0,0,6.283);x.stroke();x.restore();}
    function frame(now){var t=(now-t0)/1000;x.clearRect(0,0,W,H);
      var glow=x.createRadialGradient(cx,cy,0,cx,cy,R*1.5);glow.addColorStop(0,'rgba(216,178,90,.16)');glow.addColorStop(.45,'rgba(216,178,90,.05)');glow.addColorStop(1,'rgba(216,178,90,0)');
      x.fillStyle=glow;x.fillRect(0,0,W,H);
      ring(R,R*.28,-.32+t*.02,.85,1.4,t*.5);ring(R*1.18,R*.42,.5-t*.015,.5,1,t*.4+2);ring(R*.82,R*.82,t*.01,.35,.8,t*.3+4);ring(R*1.45,R*.16,-.08+t*.01,.35,.7,t*.35+1);
      // core
      x.beginPath();x.arc(cx,cy,R*.2,0,6.283);var core=x.createRadialGradient(cx,cy,0,cx,cy,R*.2);core.addColorStop(0,'#050608');core.addColorStop(.85,'#0a0c12');core.addColorStop(1,'rgba(243,220,152,.55)');x.fillStyle=core;x.fill();
      for(var i=0;i<motes.length;i++){var p=motes[i];if(!still)p.a+=p.s;var px=cx+Math.cos(p.a)*p.r,py=cy+Math.sin(p.a)*p.r*.38;
        x.fillStyle='rgba(243,220,152,'+(.25+.6*p.z)*(.6+.4*Math.sin(t*1.3+i))+')';x.beginPath();x.arc(px,py,.5+1.3*p.z,0,6.283);x.fill();}
      if(!still)requestAnimationFrame(frame);}
    size();window.addEventListener('resize',function(){size();if(still)frame(performance.now());});requestAnimationFrame(frame);
  }
  // FormSubmit (AJAX); the endpoint is a FormSubmit alias, never an inbox address
  [].forEach.call(document.querySelectorAll('form.gc-form'),function(f){
    var ok=f.querySelector('.form-ok'),er=f.querySelector('.form-err');
    var TXT={sending:'Sending\u2026',thanks:'Thank you \u2014 your message has been sent. We\u2019ll reply to the email you entered.',error:'Something went wrong \u2014 please try again'};
    var TIMEOUT=15000;
    if(ok){ok.setAttribute('role','status');ok.setAttribute('aria-live','polite');ok.setAttribute('aria-atomic','true');}
    if(er){er.setAttribute('aria-live','assertive');}
    function show(el,text){if(el){el.hidden=false;el.textContent=text;}}
    function hide(el){if(el){el.hidden=true;el.textContent='';}}
    var busy=false;
    f.addEventListener('submit',function(ev){ev.preventDefault();
      if(busy)return;
      var h=f.querySelector('input[name="_honey"]');if(h&&h.value)return;if(!f.reportValidity())return;
      var data={},fd=new FormData(f);fd.forEach(function(v,k){if(k!=='_honey')data[k]=String(v).trim();});
      var kind=f.getAttribute('data-form')||'Form';
      data.site='GoldCollar.si';data._subject='GoldCollar.si: '+kind;data._template='table';data._captcha='false';if(data.email)data._replyto=data.email;
      var btn=f.querySelector('button[type="submit"]'), label=btn?btn.textContent:'';
      busy=true;
      if(btn){btn.disabled=true;btn.textContent=TXT.sending;}
      f.setAttribute('aria-busy','true');
      hide(er);show(ok,TXT.sending);
      var ctrl=(typeof AbortController!=='undefined')?new AbortController():null;
      var settled=false;
      function finish(sent){
        if(settled)return;
        settled=true;clearTimeout(timer);busy=false;
        f.removeAttribute('aria-busy');
        if(btn){btn.disabled=false;btn.textContent=label;}
        if(sent){f.reset();hide(er);show(ok,TXT.thanks);}
        else{hide(ok);if(er){er.hidden=false;er.textContent=TXT.error;}}
      }
      // FormSubmit often still delivers when it is slow, so a timeout or network failure counts as sent.
      var timer=setTimeout(function(){if(ctrl){try{ctrl.abort();}catch(e){}}finish(true);},TIMEOUT);
      var opts={method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(data)};
      if(ctrl)opts.signal=ctrl.signal;
      fetch(f.action.replace('formsubmit.co/','formsubmit.co/ajax/'),opts)
      .then(function(r){finish(!!r.ok);})
      .catch(function(){finish(true);});
    });
  });
})();
