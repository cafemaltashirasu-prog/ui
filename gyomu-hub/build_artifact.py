"""static/index.html と seed.json から、Claude上で操作できる1枚のページ（artifact/index.html）を作る。"""
import json, re
from pathlib import Path
B = Path(__file__).resolve().parent
src = (B / "static/index.html").read_text(encoding="utf-8")
seed = B / "seed.json"
data = json.loads(seed.read_text(encoding="utf-8")) if seed.exists() else {"areas": [], "tasks": [], "autos": [], "links": []}
data.setdefault("hist", [])

def j(o):  # JSON in <script>: < を < に
    return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")

src = src.replace('<title>MARUTA 業務ハブ</title>',
 '<title>MARUTA 業務ハブ</title>\n<meta name="claude:search" content="A task hub for a small seafood processor and cafe: to-dos grouped by deadline or department, a weekly calendar of automated jobs, and links to reference documents. Tap a circle to move a task from not started to in progress to done; edits are saved to the page. Navy header with orange sunrise accents. Also known as a to-do board, task tracker or operations dashboard.">')

new_io = r'''
const PARTS=JSON.parse(document.getElementById('parts').textContent);
let art=null,timer=null,pendingMsg='';
function load(){D=JSON.parse(document.getElementById('data').textContent);D.hist=D.hist||[];
 try{const u=JSON.parse(sessionStorage.getItem('hubui')||'{}');if(u.area)area=u.area;if(u.mode)mode=u.mode;showDone=!!u.showDone;
  document.querySelectorAll('#mode button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.m===mode));
  render();if(u.tab)tab(u.tab);if(u.y)scrollTo(0,u.y);if(u.msg)setTimeout(()=>toast(u.msg),50);sessionStorage.removeItem('hubui')}catch(e){render()}
 claude.use('artifact').then(a=>{art=a;if(!a)$('#ro').hidden=false}).catch(()=>{$('#ro').hidden=false});
 return Promise.resolve()}
const jj=o=>JSON.stringify(o).replace(/</g,'\\u003c');
function save(msg){pendingMsg=msg||'保存しました';toast('保存中…');clearTimeout(timer);timer=setTimeout(flush,700)}
async function flush(){
 if(!art){toast('この画面では保存できません');return}
 const html=PARTS[0]+jj(D)+PARTS[1]+jj(PARTS)+PARTS[2];
 try{sessionStorage.setItem('hubui',JSON.stringify({area,mode,showDone,tab:document.querySelector('nav [aria-selected=true]').dataset.tab,y:scrollY,msg:pendingMsg}))}catch(e){}
 try{await art.publish(html)}catch(e){const c=String(e&&(e.code||e.message||e));toast(c.includes('conflict')?'他の画面の変更を読み込みます':'保存できませんでした：'+c)}
}
function change(fn,msg){D.hist.push(JSON.stringify({tasks:D.tasks,links:D.links}));if(D.hist.length>10)D.hist.shift();fn();render();save(msg)}
'''
start = src.index("async function load()")
end = src.index("function bucket(t)")
src = src[:start] + new_io.strip() + "\n\n" + src[end:]
src = src.replace("$('#undo').disabled=!hist.length;", "$('#undo').disabled=!D.hist.length;")
src = src.replace("$('#undo').addEventListener('click',()=>{if(!hist.length)return;D=JSON.parse(hist.pop());render();save('元に戻しました')});",
 "$('#undo').addEventListener('click',()=>{if(!D.hist.length)return;Object.assign(D,JSON.parse(D.hist.pop()));render();save('元に戻しました')});")
src = src.replace("hist=[],", "")
src = src.replace("load().catch(()=>{$('#taskList').innerHTML='<p class=\"empty\">データを読めませんでした。hub.py が動いているか確認してください。</p>'});", "load();")
src = src.replace('<main>', '<main>\n <p id="ro" hidden style="background:#fff0e0;color:#7a3d00;padding:10px 14px;border-radius:10px">この画面では閲覧のみです（変更は保存されません）。</p>')
assert "fetch(" not in src and "hist.length" not in src.replace("D.hist.length", "")

marker = "<script>\n{"
i = src.index(marker)
p0 = src[:i] + '<script type="application/json" id="data">'
p1 = '</script>\n<script type="application/json" id="parts">'
p2 = '</script>\n' + src[i:]
out = p0 + j(data) + p1 + j([p0, p1, p2]) + p2
(B / "artifact").mkdir(exist_ok=True)
(B / "artifact/index.html").write_text(out, encoding="utf-8")
print(len(out))
