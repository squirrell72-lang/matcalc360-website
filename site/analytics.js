/* Optional public marketing analytics. Does not collect calculator input or private locations. */
(function () {
  'use strict';
  if (location.hostname !== 'matcalc360.com' || navigator.globalPrivacyControl === true) return;
  var id='G-Z27TKRTGYH', key='matcalc360:analytics-consent';
  function read(){try{return localStorage.getItem(key)}catch(_){return null}}
  function save(value){try{localStorage.setItem(key,value)}catch(_){}}
  function start(){
    if(window.__mcAnalytics)return;
    window.__mcAnalytics=true;
    window['ga-disable-'+id]=false;
    window.dataLayer=window.dataLayer||[];
    window.gtag=window.gtag||function(){window.dataLayer.push(arguments)};
    window.gtag('js', new Date());
    var ref='';try{ref=document.referrer?new URL(document.referrer).origin:''}catch(_){}
    window.gtag('config',id,{allow_google_signals:false,allow_ad_personalization_signals:false,page_location:location.origin+location.pathname,page_referrer:ref});
    var tag=document.createElement('script');tag.async=true;
    tag.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.appendChild(tag);
  }
  document.addEventListener('click',function(event){
    if(read()!=='yes'||typeof window.gtag!=='function'||!(event.target instanceof Element))return;
    var a=event.target.closest('a[href]');if(!a)return;
    try{var url=new URL(a.href);if(url.hostname==='matcalc360.pro')window.gtag('event','calculator_open',{calculator_path:url.pathname,page_location:location.origin+location.pathname});}catch(_){}
  },true);
  var panel=document.createElement('aside');panel.setAttribute('aria-label','Analytics preferences');
  panel.style.cssText='position:fixed;bottom:12px;right:12px;z-index:9999;background:#18202a;color:#fff;border:1px solid #64748b;border-radius:8px;padding:12px;max-width:min(340px,calc(100vw - 24px));font:15px/1.4 system-ui,sans-serif;box-shadow:0 3px 16px #0005';
  var p=document.createElement('p');p.style.margin='0 0 10px';p.textContent='Optional Google Analytics helps us understand which tools and guides visitors use.';panel.appendChild(p);
  function button(label,fn){var b=document.createElement('button');b.type='button';b.textContent=label;b.style.cssText='margin:3px;padding:8px;color:#18202a;background:#fff;border-radius:4px;border:0;font:inherit;cursor:pointer';b.onclick=fn;panel.appendChild(b);}
  function choice(value){save(value);window['ga-disable-'+id]=value!=='yes';if(value==='yes')start();p.textContent='Analytics '+(value==='yes'?'enabled.':'disabled.');panel.hidden=true;preferences.hidden=false;}
  button('Allow',function(){choice('yes')});button('Decline',function(){choice('no')});
  var preferences=document.createElement('button');preferences.type='button';preferences.textContent='Analytics preferences';preferences.style.cssText='position:fixed;right:12px;bottom:12px;z-index:9998;background:#18202a;color:#fff;padding:8px;border-radius:5px;border:1px solid #64748b;font:12px/1.4 system-ui,sans-serif';preferences.onclick=function(){preferences.hidden=true;panel.hidden=false;};
  document.body.appendChild(panel);document.body.appendChild(preferences);
  panel.hidden=read()==='yes'||read()==='no';preferences.hidden=!panel.hidden;
  if(read()==='yes')start();
})();
