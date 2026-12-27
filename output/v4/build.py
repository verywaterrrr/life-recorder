from pathlib import Path
import markdown,base64
def read(p):return Path(p).read_text()
def md(p):return markdown.markdown(read(p),extensions=['fenced_code'])
src={k:(v,u) for k,v,u in [l.split('|') for l in read('sources.txt').splitlines()]}
rows=''
n=0
for line in read('features.txt').splitlines():
 if line.startswith('#'):
    if rows:rows+='</section>'
    rows+='<section><h2>'+line[1:]+'</h2>'
 else:
    family,refs,stage,name,desc=line.split('|')
    links=' '.join(f'<a href="{src[r][1]}" title="{src[r][0]}">[{r}]</a>' for r in refs.split())
    n+=1
    rows+=f'<article data-stage="{stage}"><small>{family}<br><em>{stage}</em></small><div><b>{name}</b> {links}<br>{desc}</div></article>'
rows+='</section>'
sources=''.join(f'<p><a href="{u}">[{k}]   {v}</a></p>' for k,(v,u) in src.items())
html="""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Life Recorder · RayNeo research and build plan</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f8f8f4;color:#18353b;font:17px/1.6 -apple-system,BlinkMacSystemFont,Arial,sans-serif}main,nav{max-width:970px;margin:auto;padding:0 6%}nav{display:flex;gap:18px;align-items:center;padding-block:22px;font-size:14px;flex-wrap:wrap}nav strong{margin-right:auto}a{color:#006860;text-underline-offset:4px}header{background:#10363b;color:white;display:grid;grid-template-columns:1fr 1fr;align-items:center}header div{padding:9%}img{width:100%;height:100%;object-fit:cover}h1,h2,h3{line-height:1.12;letter-spacing:-.035em}header h1{font-size:clamp(40px,5vw,88px);margin:22px 0}header small{color:#ffb082;letter-spacing:2px}main{padding-bottom:60px}main h1{margin:75px 0 20px;font-size:clamp(35px,5vw,54px)}h2{margin-top:42px;font-size:26px}h3{margin-top:32px}article{display:grid;grid-template-columns:19% 1fr;border-top:1px solid #ccd7d3;padding:14px 0;gap:10px;break-inside:avoid}article a{font-size:13px;text-decoration:none}small{font-weight:650}em{color:#a74718;font-style:normal;font-weight:500}input,select{font:inherit;background:white;color:inherit;border:1px solid #aabbb8;border-radius:6px;padding:10px;max-width:100%}aside{display:flex;gap:8px;flex-wrap:wrap;align-items:center}input{flex:1;min-width:145px}li{margin-bottom:12px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#e6eeea;padding:18px;font-size:14px}code{overflow-wrap:anywhere}footer{font-size:15px}footer p{margin:6px 0}[hidden]{display:none} @media(max-width:700px){header{display:block}header img{display:block}nav{gap:12px}body{font-size:16px}article{grid-template-columns:23% 1fr}}@media print{nav,aside{display:none}main{padding:0}body{font-size:11pt}h1,h2,h3{break-after:avoid}main h1{break-before:page;margin:0}header{color:#10363b}a{text-decoration:none}}
</style><nav><strong>LR / 04</strong><a href="#features">Research</a><a href="#plan">Software</a><a href="#case">Enclosure</a><a href="#sources">Sources</a></nav>
<header><div><small>DESIGN STUDY　/　27 DEC 2026</small><h1>Life Recorder</h1>Capture a conversation. Find the exact moment a decision changed. Turn it into a reminder you control.</div><img alt="Pendant concept and open shell" src="data:image/png;base64,"""+base64.b64encode(Path('preview.png').read_bytes()).decode()+""""></header>
<main><div id="features"><h1>RayNeo feature inventory</h1>
<p><b>Start with 雷鳥 iO.</b> Its memory and transcription tools fit a microphone pendant. Put the timeline, captions and review controls on the phone. V3 and V4 show what a camera adds. X3 Pro shows where a display and apps become useful.</p>
<p>RayNeo lists <a href="https://www.rayneo.cn/support.html">separate companion apps</a> for iO and V/X. This inventory groups publicly documented functions across releases. Shared app entries do not establish support on each model. China and global editions differ, and features may require particular firmware, accounts or regions. No retail device was tested. Air and GT entertainment displays are outside this comparison.</p>
<p><b>Core</b> means build the essential workflow first. <b>Next</b> adds phone features after validation. <b>Later</b> needs extra hardware, services or a separate decision. <b>Watch</b> means announced only. These are our priorities. Source letters open the evidence.</p>
<aside><input id="q" placeholder="Search features or models" aria-label="Find features"><select id="stage" aria-label="Build phase"><option value="">All phases</option><option>Core</option><option>Next</option><option>Later</option><option>Watch</option></select><small id="count"></small></aside>"""+rows+"""</div><div id="plan">"""+md('Software.md')+"""</div><div id="case">"""+md('Hardware.md')+"""</div><footer id="sources"><h1>Research sources</h1>"""+sources+"""</footer></main>
<script>
const q=document.querySelector('#q'),s=document.querySelector('#stage')
function filter(){let n=0;for(let a of document.querySelectorAll('article')){a.hidden=!!((s.value&&s.value!==a.dataset.stage)||!a.textContent.toLowerCase().includes(q.value.trim().toLowerCase()));if(!a.hidden)n++}
for(let e of document.querySelectorAll('section'))e.hidden=!e.querySelector('article:not([hidden])')
document.querySelector('#count').textContent=n+' feature groups'}
q.oninput=s.onchange=filter;filter()
</script></html>"""
Path('Life-Recorder.html').write_text(html)
print(n)
