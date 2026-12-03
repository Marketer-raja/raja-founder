"""Run from the Raja Founder repository: python fix_raja_founder.py
Updates existing files; does not upload or change founder article text.
"""
from pathlib import Path
import json, re, html, sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
files=['index.html','script.js','popup.js','privacy.html']
original={n:(root/n).read_text(encoding='utf-8') for n in files}
updated=original.copy()
def replace(s,old,new):
    if s.count(old)!=1: raise ValueError('Expected exactly one match: '+old[:100])
    return s.replace(old,new,1)
js=original['script.js']
match=re.search(r'var HISTORY=(\{[^\n]+\});',js)
if not match: raise ValueError('History mapping not found')
history=json.loads(match.group(1))
founders=json.loads((root/'founders.json').read_text(encoding='utf-8'))
links=[]
for f in founders:
    url=f.get('history') or history.get(f['n'])
    if not url or not re.fullmatch(r'[a-zA-Z0-9_-]+\.html',url) or not (root/url).is_file():
        raise ValueError('Missing or unexpected article path for '+f['n'])
    links.append('      <li><a href="'+html.escape(url,quote=True)+'">'+html.escape(f['n'])+'</a></li>')
section='''  <section class="rf-story-index" aria-labelledby="rf-story-heading">
    <h3 id="rf-story-heading">All founder stories</h3>
    <p>Read the full business journeys, timelines and sources.</p>
    <ul style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:10px 24px;text-align:left;padding-inline-start:24px">
'''+ '\n'.join(links)+'''
    </ul>
  </section>'''
s=original['index.html']
s=replace(s,'  <div class="more-wrap" id="more-wrap" hidden></div>','  <div class="more-wrap" id="more-wrap" hidden></div>\n'+section)
# Remove duplicate history observer; script.js already handles the history URL.
s,n=re.subn(r'<script>\s*/\* History button:.*?</script>\s*','',s,count=1,flags=re.S)
if n!=1: raise ValueError('Duplicate history script not found')
s=replace(s,'script.js?v=7','script.js?v=8')
s=replace(s,'popup.js?v=5','popup.js?v=6')
updated['index.html']=s
# Keep existing profile buttons, add a normal link as a sibling, not nested in a button.
js=replace(js,'b.addEventListener("click",function(){openP(i)});box.appendChild(b)});','''b.addEventListener("click",function(){openP(i)});
    var wrapper=document.createElement("div");
    wrapper.style.minWidth="0";
    b.style.width="100%";
    wrapper.appendChild(b);
    var url=f.history||HISTORY[f.n];
    if(url && /^[a-zA-Z0-9_-]+\\.html$/.test(url)){
      var link=document.createElement("a");
      link.href=url;
      link.textContent="Read full story";
      link.setAttribute("aria-label","Read full story of "+f.n);
      link.style.cssText="display:block;text-align:center;padding:10px 4px;color:inherit;text-decoration:underline";
      wrapper.appendChild(link);
    }
    box.appendChild(wrapper)});''')
updated['script.js']=js
p=original['popup.js']
p=replace(p,'var DEFAULTS = { enabled: true','var DEFAULTS = { enabled: false')
p,n=re.subn(r'  /\* automatic pop-up on every visit.*?\n  }\n','  /* Open automatically only for explicit admin preview. */\n  if (preview) setTimeout(openPopup, 300);\n',p,count=1,flags=re.S)
if n!=1: raise ValueError('Automatic pop-up block not found')
updated['popup.js']=p
p=original['privacy.html']
p=replace(p,'We only collect what you choose to give us:','We collect information you choose to provide, public founder information, and website usage information as described below:')
p=replace(p,'We use Google AdSense to show ads on rajafounder.com.','We have applied to use Google AdSense on rajafounder.com. If approved, we may display advertising through this service.')
p=replace(p,'Where the law requires it, we ask for your consent before personalised ads are shown.','Where required, consent must be obtained before relevant advertising or analytics technologies are used.')
p=replace(p,'Last updated: November 10, 2026','Last updated: December 3, 2026')
updated['privacy.html']=p
# Refresh popup cache version on all pages that use it, including founder pages.
for path in root.glob('*.html'):
    if path.name in updated: continue
    s=path.read_text(encoding='utf-8')
    if 'popup.js?v=5' in s:
        original[path.name]=s
        updated[path.name]=s.replace('popup.js?v=5','popup.js?v=6')
for n,s in updated.items():
    if s!=original[n]: (root/n).write_text(s,encoding='utf-8')
print('Updated files:')
for n in updated:
    if updated[n]!=original[n]: print(' -',n)
print(f'Added {len(links)} static founder links. Review git diff before committing.')
