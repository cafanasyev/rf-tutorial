"""Check the layout of every page and simulator on a phone screen, 380 px wide.

Reports: a page that scrolls sideways, an element that sticks out past the right edge,
text smaller than 13 px, figure labels smaller than 13 px on screen or cut off at the
edge, figure labels that overlap each other, and script errors.
Run:   python tools/audit_layout.py   (after tools/build.py; needs playwright, see screenshot.py)
Exit code 1 if anything is reported. Text drawn on a canvas is not checked: look at
tools/screenshot.py output for that.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
JS = r"""() => {
 const out=[]; const W=document.documentElement.clientWidth;
 if (document.documentElement.scrollWidth>W+1) out.push('page scrolls sideways: '+document.documentElement.scrollWidth);
 for (const el of document.querySelectorAll('body *')) {
   const r=el.getBoundingClientRect(); if(!r.width) continue;
   if (r.right>W+1 && !el.closest('pre,.table-wrap,.toc') && getComputedStyle(el).position!=='fixed') out.push('overflow '+el.tagName+' '+(el.textContent||'').trim().slice(0,40)+' right='+Math.round(r.right));
   if (el.childNodes.length && [...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())) {
     const fs=parseFloat(getComputedStyle(el).fontSize); if (el.closest('svg')) continue;
     if (fs<13 && !el.closest('.sr-only')) out.push('small '+fs+'px: '+el.textContent.trim().slice(0,40));
   }
 }
 for (const svg of document.querySelectorAll('svg')) {
   const ts=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(t=>[t,t.getBoundingClientRect()]);
   for (const [t,r] of ts) { const vb=svg.viewBox.baseVal, sc=(vb&&vb.width)?svg.getBoundingClientRect().width/vb.width:1, fs=parseFloat(t.getAttribute('font-size')||getComputedStyle(t).fontSize)*sc; if (fs<12.5) out.push('svg text small ~'+fs.toFixed(1)+': '+t.textContent.slice(0,30));
     const s=svg.getBoundingClientRect(); if (r.left<s.left-1||r.right>s.right+1) out.push('svg text cut: '+t.textContent.slice(0,30)); }
   for (let i=0;i<ts.length;i++) for (let j=i+1;j<ts.length;j++){const a=ts[i][1],b=ts[j][1];
     const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left), oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
     if (ox>2&&oy>3) out.push('svg overlap: "'+ts[i][0].textContent.slice(0,25)+'" / "'+ts[j][0].textContent.slice(0,25)+'"');}
 }
 return [...new Set(out)];
}"""


def main():
    pages = sorted(p for p in SITE.rglob("*.html") if "assets" not in p.parts)
    found = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path in pages:
            page = browser.new_page(viewport={"width": 380, "height": 800})
            errors = []
            page.on("pageerror", lambda e: errors.append(f"script error: {e}"))
            page.goto(path.as_uri())
            page.wait_for_timeout(400)
            problems = page.evaluate(JS) + errors
            if problems:
                found += len(problems)
                print("==", path.relative_to(SITE))
                for problem in problems:
                    print("  ", problem)
            page.close()
        browser.close()
    print(f"{len(pages)} pages checked, {found} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
