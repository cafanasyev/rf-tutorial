"""Build the site in site/ from the markdown in content/.

Run after any change:            python3 -I tools/build.py
Rebuild on every save:           python3 -I tools/build.py --watch

What it does:
- content/<lang>/NN-*.md  -> site/lessons/ (English) and site/uk/lessons/ (Ukrainian)
- content/<lang>/index.md -> site/index.html and site/uk/index.html
- copies assets/ and widgets/, and builds the Ukrainian widgets (tools/make_uk_widgets.py)
- writes the table of contents into site/assets/toc.js
- checks that both languages have the same blocks in the same order (assets/lang-sync.js
  relies on that), and exits with an error if they don't.

Markdown understood here (a small, strict subset):
  front matter between --- lines: title, lede, short (label in the "next" link), card (the lesson's line on the index page)
  ## h2 / ### h3 (ids sec-N / sec-N-M are added automatically)
  paragraphs, - bullet lists, 1. numbered lists, > quote, | tables |
  ```python ... ```         a code block (blank lines inside are kept). Python code is
                            coloured the way a code editor colours it; assets/code.js adds
                            a copy button and lights up every use of the name under the pointer
  **bold**, *italic*, `code`, [text](url); raw inline HTML passes through
  {{widget name | title}}   a simulator from widgets/name.html in an iframe
  {{figure name}}           the figure in content/<lang>/figures/name.html
  {{lessons}}               the list of lessons (index page)
  ::: class ... :::         a <div class="class"> around the blocks inside
"""
import html
import importlib.util
import io
import json
import keyword
import pathlib
import re
import shutil
import sys
import time
import tokenize

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
LANGS = ("en", "uk")
UI = {
    "en": {"all": "← All lessons", "skip": "Skip to the text", "open": "Open on its own",
           "other": "uk", "other_name": "Українська"},
    "uk": {"all": "← Усі уроки", "skip": "Перейти до тексту", "open": "Відкрити окремо",
           "other": "en", "other_name": "English"},
}


def page_dir(lang):
    return SITE if lang == "en" else SITE / lang


# ---------- markdown ----------

def inline(s):
    def esc(t):
        t = t.replace("&", "&amp;")
        return re.sub(r"<(?![a-zA-Z/!])", "&lt;", t)
    codes = []
    s = re.sub(r"`([^`]+)`", lambda m: codes.append(html.escape(m.group(1), quote=False)) or f"\0{len(codes) - 1}\0", s)
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return re.sub(r"\0(\d+)\0", lambda m: "<code>" + codes[int(m.group(1))] + "</code>", s)


def front_matter(text):
    meta = {}
    if text.startswith("---\n"):
        head, text = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            if line.strip():
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, text


class Ctx:
    def __init__(self, lang, root, figures):
        self.lang, self.root, self.figures = lang, root, figures

    def figure(self, name):
        p = self.figures / f"{name}.html"
        if not p.exists():
            raise SystemExit(f"missing figure: {p.relative_to(ROOT)}")
        return p.read_text(encoding="utf-8").strip().replace("{{root}}", self.root)

    def widget(self, name, title):
        if not (ROOT / "widgets" / f"{name}.html").exists():
            raise SystemExit(f"missing widget: widgets/{name}.html")
        src = f"{self.root}widgets/{name}.html" if self.lang == "en" else f"../widgets/{name}.html"
        return (f'<div class="widget-frame">\n'
                f'<iframe class="widget" src="{src}" title="{html.escape(title)}" loading="lazy"></iframe>\n'
                f'<div class="open-link"><a href="{src}" target="_blank">{UI[self.lang]["open"]}</a></div>\n'
                f'</div>')

    def tokens(self, s):
        s = re.sub(r"\{\{figure ([\w-]+)\}\}", lambda m: self.figure(m.group(1)), s)
        return re.sub(r"\{\{widget ([\w-]+) \| ([^}]+)\}\}", lambda m: self.widget(m.group(1), m.group(2).strip()), s)


# ---------- code blocks ----------

LANGUAGE_NAMES = {"python": "Python"}


def highlight_python(code):
    """Python code -> HTML in which every word sits in a span whose class says what the word is.

    Python's own tokenizer splits the code, so strings, comments and numbers are found exactly
    where Python finds them. A name is a function after `def` or before `(`, a module when an
    import brings it in, a constant when it is all capitals, and a variable otherwise.
    assets/theme.css gives each class its colour.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, SyntaxError) as e:
        sys.exit(f"build: a ```python block is not valid Python ({e}). Its first line:\n{code.splitlines()[0]}")
    starts = [0]
    for line in io.StringIO(code).readlines():
        starts.append(starts[-1] + len(line))

    def offset(row_col):
        return starts[row_col[0] - 1] + row_col[1]

    silent = {tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER}
    words = [t for t in tokens if t.type not in silent]
    modules = {t.string for t in words if t.type == tokenize.NAME and not keyword.iskeyword(t.string)
               and t.line.lstrip().startswith(("import ", "from "))}
    kinds = {t.start: "com" for t in tokens if t.type == tokenize.COMMENT}
    for n, t in enumerate(words):
        before = words[n - 1].string if n else ""
        after = words[n + 1].string if n + 1 < len(words) else ""
        if t.type == tokenize.NUMBER:
            kinds[t.start] = "num"
        elif "STRING" in tokenize.tok_name[t.type]:
            kinds[t.start] = "str"
        elif t.type != tokenize.NAME:
            continue
        elif keyword.iskeyword(t.string):
            kinds[t.start] = "kw"
        elif before == "def" or after == "(":
            kinds[t.start] = "fn"
        elif before == "class" or t.string in modules:
            kinds[t.start] = "mod"
        elif re.fullmatch(r"[A-Z][A-Z0-9_]+", t.string):
            kinds[t.start] = "const"
        else:
            kinds[t.start] = "var"

    out, pos = [], 0
    for t in tokens:
        start, end = offset(t.start), offset(t.end)
        if end <= start or start < pos:
            continue
        out.append(html.escape(code[pos:start], quote=False))
        text = html.escape(code[start:end], quote=False)
        kind = kinds.get(t.start)
        out.append(f'<span class="{kind}">{text}</span>' if kind else text)
        pos = end
    out.append(html.escape(code[pos:], quote=False))
    return "".join(out)


def code_block(code, language):
    """A ``` block -> the code in a frame, with the name of its language in a strip above it."""
    body = highlight_python(code) if language == "python" else html.escape(code, quote=False)
    name = LANGUAGE_NAMES.get(language, language)
    return f'<div class="code-block"><div class="code-head"><span>{name}</span></div><pre><code>{body}</code></pre></div>'


def blocks(text):
    """Split markdown into blocks separated by blank lines; ::: containers and ``` code stay whole."""
    out, cur, depth, code = [], [], 0, False
    for line in text.split("\n"):
        if line.startswith("```"):
            code = not code
        if line.startswith(":::") and not code:
            depth += 1 if line.strip() != ":::" else -1
        if not line.strip() and depth == 0 and not code:
            if cur:
                out.append("\n".join(cur))
                cur = []
        else:
            cur.append(line)
    if cur:
        out.append("\n".join(cur))
    return out


def render(text, ctx, lessons_html=""):
    """Markdown body -> list of top-level HTML blocks."""
    out = []
    for b in blocks(text):
        first = b.split("\n", 1)[0]
        if first.startswith(":::"):
            cls = first[3:].strip()
            inner = b.split("\n", 1)[1].rsplit("\n:::", 1)[0]
            out.append(f'<div class="{cls}">\n' + "\n".join(render(inner, ctx)) + "\n</div>")
        elif first.startswith("```"):
            body = b.split("\n", 1)[1].rsplit("\n```", 1)[0]
            out.append(code_block(body, first[3:].strip()))
        elif m := re.fullmatch(r"(#{2,3}) (.+)", b):
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif re.fullmatch(r"\{\{(widget|figure) [^}]+\}\}", b):
            out.append(ctx.tokens(b))
        elif b == "{{lessons}}":
            out.append(lessons_html)
        elif re.match(r"(- |1\. )", b):
            tag = "ul" if b.startswith("- ") else "ol"
            items = re.split(r"\n(?:- |\d+\. )", "\n" + b)[1:]
            out.append(f"<{tag}>\n" + "\n".join(f"<li>{ctx.tokens(inline(i.replace(chr(10), ' ')))}</li>" for i in items) + f"\n</{tag}>")
        elif b.startswith("> "):
            out.append(f"<blockquote>{inline(b[2:].replace(chr(10) + '> ', ' '))}</blockquote>")
        elif b.startswith("|"):
            rows = [r.strip().strip("|").split("|") for r in b.split("\n")]
            head, body = rows[0], [r for r in rows[2:]]
            cell = lambda t, c: f"<{t}>{inline(c.strip())}</{t}>"
            out.append('<div class="table-wrap">\n<table>\n<thead><tr>' + "".join(cell("th", c) for c in head) + "</tr></thead>\n<tbody>\n"
                       + "\n".join("<tr>" + "".join(cell("td", c) for c in r) + "</tr>" for r in body) + "\n</tbody>\n</table>\n</div>")
        else:
            out.append(f"<p>{ctx.tokens(inline(b.replace(chr(10), ' ')))}</p>")
    return out


def add_ids(blocks_):
    n2 = n3 = 0
    sections = []
    for i, b in enumerate(blocks_):
        m = re.fullmatch(r"<(h[23])>(.*)</\1>", b)
        if not m:
            continue
        if m.group(1) == "h2":
            n2, n3 = n2 + 1, 0
            sid = f"sec-{n2}"
        else:
            n3 += 1
            sid = f"sec-{n2}-{n3}"
        blocks_[i] = f'<{m.group(1)} id="{sid}">{m.group(2)}</{m.group(1)}>'
        sections.append([int(m.group(1)[1]), sid, html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))])
    return sections


def shape(blocks_):
    """The kind of each block, for the language parity check."""
    return [re.match(r"<(\w+)", b).group(1) + (re.search(r'class="([^"]+)"', b).group(1) if b.startswith("<div") else "") for b in blocks_]


# ---------- pages ----------

HEAD = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#faf9f6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#191919" media="(prefers-color-scheme: dark)">
<title>{title}</title>
<link rel="stylesheet" href="{a}assets/theme.css">
{scripts}<script src="{a}assets/lang-sync.js"></script>
<script src="{a}assets/toc.js" defer></script>
</head>
<body>
<a class="skip" href="#text">{skip}</a>
<main class="page">
{nav}

<h1 id="text">{title}</h1>
<p class="lede">{lede}</p>

{body}

{bottom}</main>
</body>
</html>
"""


def lesson_files(lang):
    return sorted(p for p in (CONTENT / lang).glob("[0-9]*.md"))


def build_pages():
    data, shapes = {}, {}
    metas = {lang: [front_matter(p.read_text(encoding="utf-8"))[0] for p in lesson_files(lang)] for lang in LANGS}
    for lang in LANGS:
        ui, other = UI[lang], UI[lang]["other"]
        files = lesson_files(lang)
        d = page_dir(lang)
        (d / "lessons").mkdir(parents=True, exist_ok=True)
        # from a lesson page: path back to site root, and to the other language's lessons
        to_root = "../" if lang == "en" else "../../"
        other_lessons = "../uk/lessons/" if lang == "en" else "../../lessons/"
        data[lang] = []
        for i, p in enumerate(files):
            meta, text = front_matter(p.read_text(encoding="utf-8"))
            ctx = Ctx(lang, to_root, CONTENT / lang / "figures")
            body = render(text, ctx)
            sections = add_ids(body)
            name = p.with_suffix(".html").name
            rel = ("lessons/" if lang == "en" else "uk/lessons/") + name
            data[lang].append([rel, meta["title"], sections])
            shapes[(lang, name)] = (shape(body), [s[1] for s in sections])
            lang_link = f'<a href="{other_lessons}{name}" hreflang="{other}">{ui["other_name"]}</a>'
            nav_top = f'<nav class="nav nav-top"><a href="../index.html">{ui["all"]}</a>{lang_link}</nav>'
            links = [f'<a href="../index.html">{ui["all"]}</a>']
            if i > 0:
                links.append(f'<a href="{files[i - 1].with_suffix(".html").name}">← {metas[lang][i - 1]["title"]}</a>')
            if i + 1 < len(files):
                links.append(f'<a href="{files[i + 1].with_suffix(".html").name}">{metas[lang][i + 1]["short"]} →</a>')
            bottom = '<nav class="nav" style="margin-top:32px">' + "".join(links) + lang_link + "</nav>\n"
            (d / "lessons" / name).write_text(HEAD.format(
                lang=lang, title=meta["title"], a=to_root, skip=ui["skip"], nav=nav_top, lede=meta["lede"],
                scripts=f'<script src="{to_root}assets/embed.js"></script>\n'
                + (f'<script src="{to_root}assets/code.js" defer></script>\n' if any('class="code-block"' in b for b in body) else ""),
                body="\n".join(body), bottom=bottom),
                encoding="utf-8")
        # index page
        meta, text = front_matter((CONTENT / lang / "index.md").read_text(encoding="utf-8"))
        lesson_list = '<ul class="lessons">\n' + "\n".join(
            f'  <li><a href="lessons/{p.with_suffix(".html").name}">{m["title"]}</a><span>{m["card"]}</span></li>'
            for p, m in zip(files, metas[lang])) + "\n</ul>"
        a = "" if lang == "en" else "../"
        other_index = "uk/index.html" if lang == "en" else "../index.html"
        nav = f'<nav class="nav nav-top"><span></span><a href="{other_index}" hreflang="{other}">{ui["other_name"]}</a></nav>'
        body = render(text, Ctx(lang, a, CONTENT / lang / "figures"), lesson_list)
        (d / "index.html").write_text(HEAD.format(
            lang=lang, title=meta["title"], a=a, skip=ui["skip"], nav=nav, lede=meta["lede"], scripts="",
            body="\n".join(body), bottom=""), encoding="utf-8")
    # parity
    bad = False
    names = {n for (_, n) in shapes}
    for n in sorted(names):
        en, uk = shapes.get(("en", n)), shapes.get(("uk", n))
        if en is None or uk is None:
            print(f"{n}: exists in one language only")
            bad = True
        elif en != uk:
            bad = True
            print(f"{n}: the languages differ")
            for k, (x, y) in enumerate(zip(en[0], uk[0])):
                if x != y:
                    print(f"  first difference at block {k + 1}: en {x}, uk {y}")
                    break
            else:
                if len(en[0]) != len(uk[0]):
                    print(f"  en has {len(en[0])} blocks, uk has {len(uk[0])}")
                else:
                    print("  the sections differ")
    return data, bad


def build():
    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(ROOT / "assets", SITE / "assets")
    shutil.copytree(ROOT / "widgets", SITE / "widgets")
    (SITE / ".nojekyll").touch()
    spec = importlib.util.spec_from_file_location("make_uk_widgets", ROOT / "tools" / "make_uk_widgets.py")
    uk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(uk)
    bad_widgets = uk.build(SITE / "uk" / "widgets")
    data, bad = build_pages()
    toc = SITE / "assets" / "toc.js"
    body = json.dumps(data, ensure_ascii=False, indent=1)
    toc.write_text(re.sub(r"(// BEGIN LESSONS\n).*?(\n  // END LESSONS)",
                          lambda m: m.group(1) + "  var LESSONS = " + body + ";" + m.group(2),
                          toc.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
    return not (bad or bad_widgets)


def main():
    if "--watch" not in sys.argv:
        ok = build()
        print("built site/" if ok else "built site/ with errors")
        sys.exit(0 if ok else 1)
    def stamp():
        return [(p, p.stat().st_mtime) for d in ("content", "assets", "widgets", "tools")
                for p in sorted((ROOT / d).rglob("*")) if p.is_file()]
    last = None
    while True:
        now = stamp()
        if now != last:
            try:
                print(time.strftime("%H:%M:%S"), "built" if build() else "built with errors", flush=True)
            except SystemExit as e:
                print(time.strftime("%H:%M:%S"), "error:", e, flush=True)
            last = stamp()
        time.sleep(0.5)


if __name__ == "__main__":
    main()
