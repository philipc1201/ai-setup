"""Static media gates. Mechanical checks do NOT establish legal rights or semantic truth."""
from __future__ import annotations
import re, shutil, tempfile
from collections import Counter
from datetime import date
from pathlib import Path
from .core import *

def rows_by_id(document,key):
    require(isinstance(document,dict) and document.get('schema')==1 and isinstance(document.get(key),list),'invalid '+key+' register')
    result={}
    for r in document[key]:
        require(isinstance(r,dict) and isinstance(r.get('id'),str) and r['id'] and r['id'] not in result,'duplicate/missing '+key+' ID')
        result[r['id']]=r
    return result

def preflight(root,manifest,rights,claims):
    root=Path(root).resolve()
    require(isinstance(manifest,dict) and manifest.get('schema')==1,'manifest schema required')
    require(manifest.get('inventory_complete') is True,'explicit complete inventory required')
    require(type(manifest.get('commercial')) is bool,'commercial flag required')
    require(isinstance(manifest.get('channel'),str) and manifest['channel'],'channel required')
    require(isinstance(manifest.get('territory'),str) and manifest['territory'],'territory required')
    by_asset=rows_by_id(rights,'assets');by_claim=rows_by_id(claims,'claims')
    review=manifest.get('review',{})
    require(review.get('status')=='approved' and bool(review.get('by')),'named content/rights reviewer required')
    contained(root,review.get('evidence',''))
    slides=manifest.get('assets');require(isinstance(slides,list) and slides,'at least one slide required')
    outputs=set();ids=set();allowed_resources=set();used_claims={}
    for s in slides:
        required=['id','source','output','width','height','asset_ids','claim_ids','source_sha256','minimum_text_px','safe_margin','logo_max','slide_numbers']
        require(isinstance(s,dict) and all(k in s for k in required),'missing slide field/inventory')
        require(isinstance(s['id'],str) and re.fullmatch('[a-zA-Z0-9_-]+',s['id']) and s['id'] not in ids,'invalid/duplicate slide id');ids.add(s['id'])
        relpath(s['output']);require('/' not in s['output'] and s['output'].lower().endswith('.png'),'flat PNG output filename required')
        require(s['output'].casefold() not in outputs,'duplicate output');outputs.add(s['output'].casefold())
        require(all(type(s[k]) is int and 1<=s[k]<=8192 for k in ['width','height']),'invalid dimensions')
        require(type(s['safe_margin']) is int and 0<=s['safe_margin']<min(s['width'],s['height'])/2,'bad safe margin')
        require(type(s['minimum_text_px']) is int and s['minimum_text_px']>=12,'minimum text threshold required')
        require(type(s['logo_max']) is int and 0<=s['logo_max']<=2 and type(s['slide_numbers']) is bool,'explicit logo/number options required')
        source=contained(root,s['source']);require(sha(source)==s['source_sha256'],'source changed after content approval')
        text=source.read_text(encoding='utf-8')
        require(not re.search(r'<\s*(script|iframe|object|embed)\b|\son[a-z]+\s*=|http-equiv\s*=\s*[\"\x27]?refresh',text,re.I),'static audited HTML only; active script/embed forbidden')
        require(not re.search(r'data:image|url\s*\(\s*[\"\x27]?data:',text,re.I),'embedded raster/font resources require explicit separately inventoried files')
        allowed_resources.add(str(source.resolve()))
        require(all(isinstance(s[k],list) and all(isinstance(v,str) for v in s[k]) and len(s[k])==len(set(s[k])) for k in ['asset_ids','claim_ids']),'explicit unique asset/claim ID arrays required')
        for rid in s['asset_ids']:
            r=by_asset.get(rid);require(r is not None,'missing rights row: '+rid)
            require(r.get('status')=='approved' and bool(r.get('license')),'unapproved or undefined asset license: '+rid)
            require(type(r.get('commercial_use')) is bool,'unknown commercial permission')
            require(not manifest['commercial'] or r['commercial_use'],'noncommercial license')
            require(manifest['channel'] in r.get('channels',[]),'channel not licensed')
            require(manifest['territory'] in r.get('territories',[]) or 'worldwide' in r.get('territories',[]),'territory not licensed')
            expires=r.get('expires')
            if expires is not None:
                try:end=date.fromisoformat(expires)
                except (ValueError,TypeError):raise GateError('invalid expiry')
                require(date.today()<=end,'asset expired')
            else:require(r.get('perpetual') is True,'explicit expiry or perpetual license required')
            p=contained(root,r.get('path',''));require(sha(p)==r.get('sha256'),'asset hash differs from licensed version')
            contained(root,r.get('evidence',''));allowed_resources.add(str(p.resolve()))
            for flag,proof in [('depicts_identifiable_person','model_release'),('depicts_private_property','property_release')]:
                require(type(r.get(flag)) is bool,'unknown release requirement: '+flag)
                if r[flag]:contained(root,r.get(proof,''))
            require(type(r.get('attribution_required')) is bool,'attribution requirement unknown')
            if r['attribution_required']:
                require(bool(r.get('attribution')) and r['attribution'] in s.get('attributions',[]),'required attribution missing')
        used_claims[s['id']]=[]
        for cid in s['claim_ids']:
            c=by_claim.get(cid);require(c is not None and c.get('status')=='approved','unknown/unapproved claim: '+cid)
            require(isinstance(c.get('wording'),str) and c['wording'],'claim exact wording required')
            contained(root,c.get('evidence',''));used_claims[s['id']].append(c['wording'])
    return {'status':'PRECHECK_PASS','allowed_resources':sorted(allowed_resources),'claim_wording':used_claims,'manifest_hash':digest(manifest),'legal_judgment':'human supplied, not inferred','semantic_claim_inventory':'reviewer-attested; automation cannot discover every implicit claim'}

NUMBERS=re.compile(r'(?<![0-9])[-+]?\d+(?:[,.]\d+)*(?:%|％)?')
SIMPLIFIED_PHRASES=['这款','产品','优惠','客户','价格','购买','联系我们','广告','质量','体验','计划']
def copy_check(before,after,entities,qualifiers):
    require(isinstance(before,str) and isinstance(after,str),'text inputs required')
    require(isinstance(entities,list) and isinstance(qualifiers,list) and all(isinstance(x,str) and x for x in entities+qualifiers),'protected entities/qualifiers required as arrays')
    findings=[]
    if Counter(NUMBERS.findall(before))!=Counter(NUMBERS.findall(after)):findings.append('numbers/percentages changed (including adjacent Chinese text)')
    for value in entities+qualifiers:
        if before.count(value)==0:findings.append('protected item not found in original: '+value)
        elif before.count(value)!=after.count(value):findings.append('protected wording changed: '+value)
    for phrase in SIMPLIFIED_PHRASES:
        if phrase in after:findings.append('Simplified phrase flag: '+phrase)
    return {'status':'BLOCKED' if findings else 'MECHANICAL_PASS_SEMANTIC_REVIEW_REQUIRED','findings':findings,
      'before_sha256':hashlib.sha256(before.encode()).hexdigest(),'after_sha256':hashlib.sha256(after.encode()).hexdigest(),
      'semantic_review_required':True,'locale_coverage':'limited known phrase flags; not proof of all Traditional Chinese','names_coverage':'explicit protected entities only'}

DOM_AUDIT=r'''(o) => {
 const root=document.querySelector('[data-social-canvas]');
 if(!root)return {errors:['missing data-social-canvas']};
 const rr=root.getBoundingClientRect(), errors=[];
 if(Math.round(rr.width)!==o.width||Math.round(rr.height)!==o.height)errors.push('canvas dimensions mismatch');
 if(root.scrollWidth>root.clientWidth+1||root.scrollHeight>root.clientHeight+1)errors.push('root overflow');
 if(root.querySelectorAll('[data-brand-logo]').length>o.logo_max)errors.push('too many logos');
 if(!o.slide_numbers&&root.querySelector('[data-slide-number]'))errors.push('slide number disabled');
 if(root.querySelector('[data-blurred-side-background]'))errors.push('blurred side background not permitted');
 const nodes=[root,...root.querySelectorAll('*')];
 for(const el of nodes){
   const cs=getComputedStyle(el), b=el.getBoundingClientRect();
   if(cs.display==='none'||cs.visibility==='hidden'||b.width===0||b.height===0)continue;
   const own=[...el.childNodes].filter(n=>n.nodeType===Node.TEXT_NODE&&n.textContent.trim());
   if(!own.length)continue;
   if(parseFloat(cs.fontSize)<o.minimum_text_px)errors.push('small text: '+el.textContent.trim().slice(0,35));
   if(el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1){
     // Inline text nodes have no client dimensions; Range below covers their visibility.
     if(cs.display!=='inline')errors.push('nested text overflow: '+el.textContent.trim().slice(0,35));
   }
   for(const n of own){
     const range=document.createRange();range.selectNodeContents(n);
     for(const tr of range.getClientRects()){
       if(tr.left<rr.left+o.safe_margin-2||tr.right>rr.right-o.safe_margin+2||tr.top<rr.top+o.safe_margin-2||tr.bottom>rr.bottom-o.safe_margin+2)errors.push('text outside safe zone');
       let a=el;
       while(a&&a!==document.body){
         const ac=getComputedStyle(a), ar=a.getBoundingClientRect();
         if(/hidden|clip|auto|scroll/.test(ac.overflowX)&& (tr.left<ar.left-1||tr.right>ar.right+1))errors.push('text clipped horizontally');
         if(/hidden|clip|auto|scroll/.test(ac.overflowY)&& (tr.top<ar.top-1||tr.bottom>ar.bottom+1))errors.push('text clipped vertically');
         a=a.parentElement;
       }
     }
   }
 }
 for(const im of root.querySelectorAll('img'))if(!im.complete||im.naturalWidth===0)errors.push('broken image');
 const visible=root.innerText;
 for(const c of (o.claims||[]))if(!visible.includes(c))errors.push('approved claim not present in output');
 for(const a of (o.attributions||[]))if(!visible.includes(a))errors.push('attribution not visible');
 return {errors:[...new Set(errors)],width:Math.round(rr.width),height:Math.round(rr.height),text:visible};
}'''

def embed_resources(root,source,allowed):
    """Offline composition only; turn audited local resources into data URIs. No network/navigation."""
    import base64,mimetypes,html
    text=Path(source).read_text(encoding='utf-8')
    require(not re.search(r'<\s*(base|link)\b|@import|\bsrcset\s*=',text,re.I),'use inline CSS, no base/link/import/srcset')
    def resource(value):
        value=html.unescape(value.strip())
        if value.startswith('#'):return value
        require(not re.match(r'[a-zA-Z][a-zA-Z0-9+.-]*:',value),'remote/data resource not permitted in source')
        p=(Path(source).parent/value).resolve()
        require(p.is_relative_to(Path(root).resolve()) and str(p) in allowed,'undeclared resource: '+value)
        require(p.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.gif','.woff','.woff2','.ttf','.otf'},'unsupported resource; use static raster or local font')
        mime=mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
        return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
    text=re.sub(r"\b(src|xlink:href)\s*=\s*([\"'])(.*?)\2",lambda m:m[1]+'='+m[2]+resource(m[3])+m[2],text,flags=re.I|re.S)
    text=re.sub(r"url\(\s*([\"']?)(.*?)\1\s*\)",lambda m:'url("'+resource(m[2])+'")',text,flags=re.I|re.S)
    # Prevent unquoted resource attributes that the tokenizer would otherwise miss.
    require(not re.search(r"\b(src|xlink:href)\s*=\s*[^\"'\s]",text,re.I),'resource attributes must be quoted')
    return text


def render(root,manifest_path,rights_path,claims_path,out,browser_path=None):
    from playwright.sync_api import sync_playwright
    from urllib.parse import urlparse,unquote
    root=Path(root).resolve();m=read_json(manifest_path);r=read_json(rights_path);c=read_json(claims_path)
    check=preflight(root,m,r,c);out=Path(out).resolve();require(not out.exists(),'export destination already exists; no overwrite')
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.pw-render-',dir=out.parent));results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,executable_path=browser_path) if browser_path else p.chromium.launch(headless=True)
            try:
                for s in m['assets']:
                    blocked=[];console=[]
                    ctx=browser.new_context(viewport={'width':s['width'],'height':s['height']},device_scale_factor=1,java_script_enabled=False,service_workers='block')
                    allowed={str(contained(root,s['source']).resolve())}
                    by={a['id']:a for a in r['assets']}
                    allowed|={str(contained(root,by[k]['path']).resolve()) for k in s['asset_ids']}
                    html=embed_resources(root,contained(root,s['source']),allowed)
                    def intercept(route):
                        blocked.append(route.request.url);route.abort()
                    ctx.route('**/*',intercept);page=ctx.new_page()
                    page.on('pageerror',lambda e:console.append(str(e)))
                    page.set_content(html,wait_until='load',timeout=20000)
                    page.evaluate('() => document.fonts.ready')
                    audit=page.evaluate(DOM_AUDIT,{**s,'claims':check['claim_wording'][s['id']]})
                    # Only embedded, inventoried resources are allowed; all network requests are denied.
                    require(not blocked,'undeclared/remote resource: '+repr(blocked))
                    require(not console,'browser errors: '+repr(console))
                    require(not audit['errors'],'visual gate blocked: '+repr(audit['errors']))
                    target=tmp/s['output'];page.locator('[data-social-canvas]').screenshot(path=str(target),animations='disabled')
                    from PIL import Image
                    with Image.open(target) as im:require(im.size==(s['width'],s['height']),'PNG dimensions mismatch')
                    results.append({'id':s['id'],'file':s['output'],'sha256':sha(target),'width':s['width'],'height':s['height'],'audit':audit})
                    ctx.close()
            finally:browser.close()
        report={'status':'EXPORTED_MECHANICAL_CHECKS_PASS','manifest_hash':check['manifest_hash'],'created_at':now(),'assets':results,
          'human_visual_review':'required before publishing; source approval is not screenshot approval','rights_claims':'human reviewed inventory, mechanical checks run'}
        write_json(tmp/'RESULTS.json',report);tmp.rename(out);return report
    finally:
        if tmp.exists():shutil.rmtree(tmp)
