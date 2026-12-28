
  
  var HANG_P=/\s+$/;
  
  
  function inkX(n,i){
    if(i===0&&n.parentElement.className==='ic')return n.parentElement.getBoundingClientRect().left;   
    
    var CXi=/[\u0900-\u1fff]/;
    if(CXi.test(n.data[i])||(i>0&&CXi.test(n.data[i-1]))||(i+1<n.data.length&&CXi.test(n.data[i+1]))){
      
      n.parentElement.getBoundingClientRect();
      var rg=d.createRange();rg.setStart(n,i);rg.setEnd(n,i+1);var q=rg.getClientRects()[0];return q?q.left:0}
    
    var r0=d.createRange();r0.setStart(n,i);r0.setEnd(n,i+1);var q0=r0.getClientRects()[0];
    var m=i?n.splitText(i):n,rest=m.data.length>1?m.splitText(1):null,s=d.createElement('span');
    m.parentNode.insertBefore(s,m);s.appendChild(m);var b=s.getBoundingClientRect(),x=b.left;
    if(q0&&q0.width&&(Math.abs(x-q0.left)>q0.height/4||Math.abs(b.top-q0.top)>q0.height/2))x=q0.left;
    s.parentNode.insertBefore(m,s);s.parentNode.removeChild(s);
    if(m!==n){n.data+=m.data;m.parentNode.removeChild(m)}
    if(rest){n.data+=rest.data;rest.parentNode.removeChild(rest)}
    return x;
  }
  function inkM(font,ls,t){
    var key=font+'|'+ls+'|'+t,c=inkM.c||(inkM.c={});if(c[key])return c[key];
    var cv=inkM.v||(inkM.v=d.createElement('canvas')),x=cv.getContext('2d',{willReadFrequently:true}),S=4;
    var fs=parseFloat((font.match(/(\d*\.?\d+)px/)||[0,16])[1]);
    x.font=font;if('letterSpacing' in x)x.letterSpacing=ls;var w=x.measureText(t).width,pad=Math.ceil(fs)+2;
    cv.width=Math.ceil((w+2*pad)*S);cv.height=Math.ceil(fs*3*S);
    x=cv.getContext('2d',{willReadFrequently:true});x.setTransform(S,0,0,S,0,0);x.font=font;if('letterSpacing' in x)x.letterSpacing=ls;
    x.fillStyle='#000';x.textBaseline='alphabetic';x.fillText(t,pad,fs*2);
    var W=cv.width,H=cv.height,a=x.getImageData(0,0,W,H).data,lo=-1,hi=-1;
    for(var X=0;X<W&&lo<0;X++)for(var Y=0;Y<H;Y++)if(a[(Y*W+X)*4+3]>=96){lo=X;break}
    for(X=W-1;X>=0&&hi<0;X--)for(Y=0;Y<H;Y++)if(a[(Y*W+X)*4+3]>=96){hi=X;break}
    return c[key]=lo<0?{L:0,R:0,w:w}:{L:pad-lo/S,R:(hi+1)/S-pad,w:w};
  }
  function hangOne(e){
    var t=e.getAttribute('data-t');if(t===null){t=e.textContent;e.setAttribute('data-t',t)}
    e.classList.remove('hang');e.style.removeProperty('left');e.style.removeProperty('--q');e.textContent=t;
    if(!e.offsetParent)return;
    
    var qn=1;while(qn<t.length&&/[\s\u00a0\u202f]/.test(t[qn]))qn++;
    var tn=e.firstChild,r=d.createRange();r.setStart(tn,0);r.setEnd(tn,qn);var q=r.getBoundingClientRect().width;
    e.style.setProperty('--q',q+'px');
    
    var parts=[];
    function lay(keep){
      e.textContent='';parts=[];
      (keep?t.split(/( +)/):[t]).forEach(function(s){if(!s)return;var n=d.createTextNode(s);
        if(keep&&!/^ +$/.test(s)){var sp=d.createElement('span');sp.style.whiteSpace='nowrap';sp.appendChild(n);e.appendChild(sp)}else e.appendChild(n);parts.push(n)});
    }
    var keep=/[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff]/.test(t)&&/ /.test(t);
    lay(keep);e.classList.add('hangm');
    if(keep&&e.scrollWidth>e.clientWidth+1){e.classList.remove('hangm');lay(false);e.classList.add('hangm')}
    var starts=[0],last=null,off=0;
    parts.forEach(function(n){
      for(var j=0;j<n.data.length;j++){
        var i=off+j;if(/\s/.test(t[i]))continue;
        r.setStart(n,j);r.setEnd(n,j+1);var rs=r.getClientRects();if(!rs.length)continue;var b=rs[0];
        if(last!==null&&b.top>last+b.height*.5)starts.push(i);last=b.top;
      }
      off+=n.data.length;
    });
    e.classList.remove('hangm');e.textContent=t;
    if(starts.length<2){e.style.removeProperty('--q');return}
    var lines=[];for(var k=0;k<starts.length;k++)lines.push(t.slice(starts[k],k+1<starts.length?starts[k+1]:t.length).replace(/\s+$/,''));
    e.textContent='';lines.forEach(function(s){var sp=d.createElement('span');sp.className='hl';sp.textContent=s;e.appendChild(sp)});
    e.classList.add('hang');
    var cs=getComputedStyle(e),cv=hangOne.c||(hangOne.c=d.createElement('canvas')),cx=cv.getContext('2d');
    cx.font=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
    if('letterSpacing' in cx)cx.letterSpacing=cs.letterSpacing==='normal'?'0px':cs.letterSpacing;
    var L=1/0,R=-1/0;
    [].forEach.call(e.children,function(sp,k){
      var x=sp.getBoundingClientRect().left+parseFloat(getComputedStyle(sp).paddingLeft);
      var s=lines[k],CX=/[\u0900-\u1fff]/;if(k===0)L=x-(CX.test(s[0])?inkM(cx.font,cx.letterSpacing||'0px',s):inkM(cx.font,'0px',s[0])).L;
      var s2=s.replace(HANG_P,'');if(!s2)return;var c1=s2[s2.length-1];
      if(CX.test(c1))R=Math.max(R,x+inkM(cx.font,cx.letterSpacing||'0px',s2).R);
      else R=Math.max(R,inkX(sp.firstChild,s2.length-1)+inkM(cx.font,'0px',c1).R);
    });
    var pr=e.parentNode.getBoundingClientRect(),pc=getComputedStyle(e.parentNode);
    var mid=(pr.left+parseFloat(pc.paddingLeft)+pr.right-parseFloat(pc.paddingRight))/2;
    e.style.left=(Math.round((mid-(L+R)/2)*4)/4)+'px';
  }
  
  function inkFont(e){var s=getComputedStyle(e);return s.fontStyle+' '+s.fontWeight+' '+s.fontSize+' '+s.fontFamily}
  function inkUndo(m){m.querySelectorAll('span.ic').forEach(function(s){var p=s.parentNode;while(s.firstChild)p.insertBefore(s.firstChild,s);p.removeChild(s);p.normalize()});m.querySelectorAll('br.icb').forEach(function(x){var p=x.parentNode;p.removeChild(x);p.normalize()});m.querySelectorAll('[data-one]').forEach(function(b){b.style.removeProperty('text-wrap');b.removeAttribute('data-one')})}
  function inkBox(e){var s=getComputedStyle(e);return e.tagName==='BUTTON'||parseFloat(s.borderTopWidth)>0||parseFloat(s.borderLeftWidth)>0||!/rgba\(.*,\s*0\)|transparent/.test(s.backgroundColor)}
  var INK_NEAR=.85,INK_MARK=/[\p{M}\u200c\u200d]/u;
  
  function inkGap(b){b.querySelectorAll('.nw').forEach(function(e){var t=e.nextSibling;if(t&&t.nodeType===3&&/^\s\S/.test(t.data))t.splitText(1)})}
  function inkFits(b,lines){
    var s=getComputedStyle(b);if(lines.length<2||!/balance/.test(s.textWrapStyle||s.textWrap||'')||b.querySelector('br'))return false;
    var w=(lines.length-1)*parseFloat(s.fontSize)*.4;lines.forEach(function(L){var l=1/0,r=-1/0;L.forEach(function(g){l=Math.min(l,g.l===undefined?g.x:g.l);r=Math.max(r,g.r===undefined?g.xr:g.r)});w+=r-l});
    if(w>b.getBoundingClientRect().width-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)-parseFloat(s.borderLeftWidth)-parseFloat(s.borderRightWidth))return false;
    b.style.setProperty('text-wrap','wrap');b.setAttribute('data-one','');return true}
  
  function inkWhole(lines){
    var by=new Map(),W=/\s/;lines.forEach(function(L){L.forEach(function(g){if(!by.has(g.n))by.set(g.n,[]);by.get(g.n).push(g)})});
    by.forEach(function(v,n){var t=n.data;v.sort(function(p,q){return p.a-q.a});v.forEach(function(g,i){
      var end=i+1<v.length?v[i+1].a:t.length,lo=i?v[i-1].b+1:0;
      while(g.a>lo&&!W.test(t[g.a-1]))g.a--;
      while(g.b+1<end&&INK_MARK.test(t[g.b+1]))g.b++;
      var k=g.b+1;while(k<end&&!W.test(t[k]))k++;if(k===t.length||W.test(t[k]))g.b=k-1})})}
  
  function inkFix(lines,rtl){
    var by=new Map(),r=d.createRange();
    function flow(e){while(getComputedStyle(e).display==='inline')e=e.parentElement;return e}
    lines.forEach(function(L){L.forEach(function(g){if(!by.has(g.n))by.set(g.n,[]);by.get(g.n).push(g)})});
    by.forEach(function(v,n){v.sort(function(p,q){return q.a-p.a}).forEach(function(g){
      if(g.b+1<n.data.length)n.splitText(g.b+1);var t=g.a?n.splitText(g.a):n,sp=d.createElement('span');sp.className='ic';
      t.parentNode.insertBefore(sp,t);sp.appendChild(t);g.n=t;g.b-=g.a;g.a=0;g.sp=sp})});
    for(var k=1;k<lines.length;k++){var p=null,c=null;   
      lines[k-1].forEach(function(g){if(!p||p.sp.compareDocumentPosition(g.sp)&4)p=g});lines[k].forEach(function(g){if(!c||c.sp.compareDocumentPosition(g.sp)&2)c=g});
      if(!(p.sp.compareDocumentPosition(c.sp)&4)||flow(p.sp)!==flow(c.sp)||(rtl?c.r<=p.l+1:c.x>=p.xr-1))continue;   
      r.setStartAfter(p.sp);r.setEndBefore(c.sp);if(r.cloneContents().querySelector('br'))continue;
      var br=d.createElement('br');br.className='icb';c.sp.parentNode.insertBefore(br,c.sp)}
  }
  function inkLines(b,set){
    var w=d.createTreeWalker(b,NodeFilter.SHOW_TEXT),lines=[],tops=[],r=d.createRange();
    for(var n;(n=w.nextNode());){
      var e=n.parentElement,ok=true;
      while(e&&e!==b){var ds=getComputedStyle(e).display;if(set.has(e)||(ds!=='inline'&&ds!=='inline-block')||e.tagName==='RT'||e.classList.contains('hang')){ok=false;break}e=e.parentElement}
      if(!ok)continue;
      for(var i=0;i<n.data.length;i++){
        if(/\s/.test(n.data[i]))continue;
        r.setStart(n,i);r.setEnd(n,i+1);var q=r.getClientRects()[0];if(!q||!q.width)continue;
        var y=(q.top+q.bottom)/2,k=-1;for(var j=0;j<tops.length;j++)if(Math.abs(tops[j]-y)<q.height*.45){k=j;break}
        if(k<0){k=tops.length;tops.push(y);lines.push([])}
        var L=lines[k],g=null;for(j=0;j<L.length;j++)if(L[j].n===n){g=L[j];break}
        if(g){if(i<g.a){g.a=i;g.x=q.left}if(i>g.b){g.b=i;g.xr=q.right}}else L.push({n:n,a:i,b:i,x:q.left,xr:q.right});
      }
    }
    
    inkWhole(lines);return lines}
  function inkOne(b,cx,set,all,rep){
    if(!rep)inkGap(b);
    var lines=inkLines(b,set);
    if(!rep){if(inkFits(b,lines))lines=inkLines(b,set);inkFix(lines,false)}
    var bs=getComputedStyle(b),br=b.getBoundingClientRect(),mid=(br.left+parseFloat(bs.paddingLeft)+parseFloat(bs.borderLeftWidth)+br.right-parseFloat(bs.paddingRight)-parseFloat(bs.borderRightWidth))/2;
    var ink=[];
    lines.forEach(function(L){
      L.sort(function(u,v){return u.x-v.x});
      var f=L[0],s=f.n.data.slice(f.a,f.b+1),ls;
      function font(el){cx.font=inkFont(el);ls=getComputedStyle(el).letterSpacing;if('letterSpacing' in cx)cx.letterSpacing=ls==='normal'?'0px':ls}
      
      var CX=/[\u0900-\u1fff]/;
      font(f.n.parentElement);var c0=f.n.data[f.a],inkL;f.x=inkX(f.n,f.a);
      inkL=f.x-(CX.test(c0)?inkM(cx.font,ls==='normal'?'0px':ls,s):inkM(cx.font,'0px',c0)).L;
      var inkR=null;
      for(var j=L.length-1;j>=0&&inkR===null;j--){
        var g=L[j],t=g.n.data.slice(g.a,g.b+1).replace(HANG_P,'');if(!t.replace(/\s/g,''))continue;
        t=t.replace(/\s+$/,'');font(g.n.parentElement);var c1=t[t.length-1];
        if(CX.test(c1))inkR=(g===f?f.x:inkX(g.n,g.a))+inkM(cx.font,ls==='normal'?'0px':ls,t).R;
        else inkR=inkX(g.n,g.a+t.length-1)+inkM(cx.font,'0px',c1).R;
      }
      if(inkR===null)return;
      ink.push({L:L,l:inkL,r:inkR});
    });
    
    var sh=0,l1=b.getAttribute('data-l1');
    if(ink.length>1&&ink[0].L===lines[0]){
      if(l1)sh=parseFloat(l1)*parseFloat(bs.fontSize);
      else if(lines.length===2&&ink.length===2&&!b.closest('.hero,.acct,.tm-art')){var w1=ink[0].r-ink[0].l,w2=ink[1].r-ink[1].l;if(w2>w1&&w1>=w2*INK_NEAR&&inkFont(ink[0].L[0].n.parentElement)===inkFont(ink[1].L[0].n.parentElement))sh=(w1-w2)/2}
    }
    ink.forEach(function(o,k){
      var L=o.L,dx=Math.round((mid+(k===0?sh:0)-(o.l+o.r)/2)*4)/4;
      if(rep){all.push({t:L.map(function(g){return g.n.data.slice(g.a,g.b+1)}).join(''),dx:-dx,sh:k===0?sh:0});return}
      if(Math.abs(dx)>=.25)L.forEach(function(g){g.sp.style.left=dx+'px'});
    });
  }
  function inkList(m){
    return [].filter.call(m.querySelectorAll('*'),function(e){
        if(!e.offsetParent||e.closest('.hero .by')||e.closest('.hang'))return false;
        var s=getComputedStyle(e);if(s.textAlign!=='center'||s.display==='inline'||s.display==='none')return false;
        if(s.display==='inline-block'&&!inkBox(e)&&e.parentElement&&getComputedStyle(e.parentElement).textAlign==='center')return false;
        for(var c=e.firstChild;c;c=c.nextSibling){if(c.nodeType===3&&c.data.trim())return true;if(c.nodeType===1){var ds=getComputedStyle(c).display;if(ds==='inline'||ds==='inline-block')return true}}
        return false;
      });
  }
  
  function inkMeasure(m){var cx=d.createElement('canvas').getContext('2d'),list=inkList(m),set=new Set(list),all=[],out=[];
    list.forEach(function(b){var a=[];inkOne(b,cx,set,a,true);a.forEach(function(x){out.push({tag:b.tagName.toLowerCase()+'.'+[].join.call(b.classList,'.'),text:x.t,dx:x.dx,sh:x.sh})})});return out}
  
  function tmAxis(){d.querySelectorAll('main.cur .tm-art').forEach(function(a){
    var w=0,l=0,W=a.offsetWidth;[].forEach.call(a.children,function(e){if(e.tagName!=='SPAN')return;if(e.classList.contains('ls'))l=e.offsetWidth;else w=Math.max(w,e.offsetWidth)});
    if(!w)return;a.style.setProperty('--tw',w+'px');a.style.setProperty('--lx',Math.max(0,Math.ceil(Math.min(.58*W,.97*W-w)+w/2+l/2-.985*W))+'px')})}
  
  
  function keySpan(e){
    var w=d.createTreeWalker(e,NodeFilter.SHOW_TEXT),a=null,z=null,ai,zi,za,r=d.createRange(),n,CX=/[\u0900-\u1fff]/;
    while((n=w.nextNode())){if(!n.data.trim())continue;var h=n.data.length-n.data.trimStart().length;if(!a){a=n;ai=h}z=n;za=h;zi=n.data.trimEnd().length-1}
    if(!a)return null;
    function box(n,i,step){for(;i>=0&&i<n.data.length;i+=step){r.setStart(n,i);r.setEnd(n,i+1);var q=r.getClientRects()[0];if(q&&q.width)return q}return null}
    var p=box(a,ai,1),q=box(z,zi,-1);if(!p||!q||Math.abs(p.top-q.top)>p.height/2)return null;
    function m(n,i,j){var s=getComputedStyle(n.parentElement),ls=s.letterSpacing;return CX.test(n.data.slice(i,j+1))?inkM(inkFont(n.parentElement),ls==='normal'?'0px':ls,n.data.slice(i,j+1)):null}
    function end(n,i,j){r.setStart(n,i);r.setEnd(n,j+1);return r.getBoundingClientRect().right}
    var ae=a.data.trimEnd().length-1,A=m(a,ai,ae),Z=m(z,za,zi),l=A?inkX(a,ai)-A.L:inkX(a,ai)-inkM(inkFont(a.parentElement),'0px',a.data[ai]).L,
        g=Z?end(z,za,zi)-Z.w+Z.R:inkX(z,zi)+inkM(inkFont(z.parentElement),'0px',z.data[zi]).R;
    return {l:l,r:g}}
  function keyLine(m,rtl){m.querySelectorAll('.tm-key li').forEach(function(li){
    var b=li.querySelector('b'),s=li.querySelector('small');if(!b||!s)return;s.style.position='';s.style.left='';if(!s.offsetParent)return;
    var one=rtl?function(e){var L=linesR2L(e);return L.length===1?L[0]:null}:keySpan,x=one(b),y=one(s);if(!x||!y)return;
    var dx=Math.round(((x.l+x.r)/2-(y.l+y.r)/2)*4)/4;if(dx){s.style.position='relative';s.style.left=dx+'px'}})}
  function ink(){
    tmAxis();
    var cx=(hangOne.c||(hangOne.c=d.createElement('canvas'))).getContext('2d');
    d.querySelectorAll('main.cur:not([dir="rtl"])').forEach(function(m){
      inkUndo(m);if(getComputedStyle(m).display==='none')return;
      var list=inkList(m),set=new Set(list);
      list.forEach(function(b){inkOne(b,cx,set)});
      keyLine(m,false);
    });
  }
  
