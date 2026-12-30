#!/usr/bin/env python3
"""
Build the notes site: content/**/*.md  ->  static HTML at the repository root.

Run:  python3 build.py            (needs `markdown`)
Out:  index.html, 404.html, search.json, n/<subject>/<note>/, s/<subject>/,
      study-orders/, coverage/, review-register/, content/**/index.html (old-URL redirects)

Nothing under content/ is modified except that build.py never writes there
apart from the redirect stubs, which it owns and cleans up first.
"""

import json
import os
import re
import shutil
import sys
import time
from datetime import date
from html import escape as esc, unescape as unesc
from urllib.parse import quote

import markdown
from markdown.extensions.toc import slugify as _md_slugify

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
SITE_TITLE = "My Obsidian Notes"
# GitHub Pages serves this repository at /<repo>/, so every absolute URL needs
# the base path in front of it.
BASE = os.environ.get("SITE_BASE", "/obsidian-notes").rstrip("/")

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

SUBJECTS = [
    dict(key="dsa", name="DSA", dir="DSA", blurb="Timed practice sets"),
    dict(key="oops", name="OOPs", dir="01 OOPs", blurb="Java, OOP and multithreading"),
    dict(key="dbms", name="DBMS", dir="02 DBMS", blurb="Lectures, transactions and scaling"),
    dict(key="sql", name="SQL", dir="02 DBMS/01 DBMS/02 SQL", blurb="Queries, joins and windows"),
    dict(key="os", name="OS", dir="03 OS", blurb="Processes, memory and file systems"),
    dict(key="cn", name="CN", dir="04 CN", blurb="Layers, addressing and transport"),
    dict(key="spring-boot", name="Spring Boot", dir="05 SpringBoot", blurb="MVC, JPA and security"),
    dict(key="system-design", name="System Design", dir="06 System Design", blurb="Basics, estimation and LLD"),
    dict(key="projects", name="Projects", dir="07 Projects", blurb="Project questions and drills"),
]

TITLE_FIX = {
    "ORDER": "Study order",
    "NOTES": "Notes",
}

# Pages the notes link to but which are not markdown files: generated here so
# that the links resolve instead of 404ing.
GENERATED = [
    dict(key="study-orders", title="00 Study topic orders",
         blurb="Every subject's study sequence in one place"),
    dict(key="coverage", title="Fresher SDE coverage review - 2026-12-30",
         blurb="What this repo actually covers, per subject"),
    dict(key="review-register", title="Non-DSA review register",
         blurb="Tick notes off as you can explain them without looking"),
]

BUILT = date.today().isoformat()

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def natural(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def strip_num(s):
    """'01 Phase 2 Spring JPA' -> 'Phase 2 Spring JPA'."""
    return re.sub(r"^\d+[\s._-]+", "", s).strip()


def norm_key(s):
    s = strip_num(s or "").lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def my_slug(value, separator="-"):
    v = re.sub(r"<[^>]+>", "", value or "")
    v = v.lower().strip()
    v = re.sub(r"[^\w\s-]", "", v)
    v = re.sub(r"[\s_]+", separator, v)
    v = re.sub(separator + r"{2,}", separator, v)
    return v.strip(separator) or "section"


def url_path(*parts):
    return BASE + "/" + "/".join(quote(p, safe="") for p in parts if p != "") + "/"


def file_url(relpath):
    return BASE + "/content/" + quote(relpath.replace(os.sep, "/"), safe="/")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


WRITTEN = set()


def write(path, text):
    path = os.path.normpath(path)
    WRITTEN.add(os.path.abspath(path))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                if fh.read() == text:
                    return
        except OSError:
            pass
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def prune():
    """Delete generated files that this run did not write."""
    for top in ("n", "s", "study-orders", "coverage", "review-register"):
        if not os.path.isdir(top):
            continue
        for dirpath, dirnames, filenames in os.walk(top):
            for f in filenames:
                p = os.path.normpath(os.path.join(dirpath, f))
                if os.path.abspath(p) not in WRITTEN:
                    os.remove(p)
    for dirpath, dirnames, filenames in os.walk(CONTENT):
        if "index.html" in filenames:
            p = os.path.normpath(os.path.join(dirpath, "index.html"))
            if os.path.abspath(p) not in WRITTEN:
                os.remove(p)


# --------------------------------------------------------------------------- #
# Note model
# --------------------------------------------------------------------------- #

class Note:
    __slots__ = ("path", "rel", "subject", "parts", "stem", "title", "slug",
                 "url", "old_url", "order", "body", "html", "toc", "words")

    def __init__(self, path, rel, subject, parts, stem):
        self.path = path
        self.rel = rel                    # relative to content/, no extension
        self.subject = subject
        self.parts = parts                # subgroup dir names, wrappers removed
        self.stem = stem
        self.title = make_title(stem)
        self.slug = ""
        self.url = ""
        self.old_url = ""
        self.order = (0, [])
        self.body = ""
        self.html = ""
        self.toc = []
        self.words = 0

    @property
    def group(self):
        return " \u203a ".join(strip_num(p) for p in self.parts)


def make_title(stem):
    t = strip_num(stem)
    return TITLE_FIX.get(t, t) or stem


def discover():
    sub_dirs = {s["key"]: os.path.normpath(os.path.join(CONTENT, s["dir"])) for s in SUBJECTS}
    notes = []
    for sub in SUBJECTS:
        base = sub_dirs[sub["key"]]
        if not os.path.isdir(base):
            print("missing subject dir:", base, file=sys.stderr)
            continue
        nested = [p for k, p in sub_dirs.items() if k != sub["key"] and p.startswith(base + os.sep)]
        for dirpath, dirnames, filenames in os.walk(base):
            if any(dirpath == n or dirpath.startswith(n + os.sep) for n in nested):
                dirnames[:] = []
                continue
            dirnames.sort(key=natural)
            for fn in sorted(filenames, key=natural):
                if not fn.endswith(".md"):
                    continue
                full = os.path.join(dirpath, fn)
                rel_dir = os.path.relpath(dirpath, base)
                parts = [] if rel_dir == "." else [p for p in rel_dir.split(os.sep) if p]
                rel = os.path.relpath(full, CONTENT)[:-3]
                notes.append(Note(full, rel, sub["key"], parts, fn[:-3]))
    # Drop leading wrapper folders (subject-named, or holding every note).
    by_sub = {}
    for n in notes:
        by_sub.setdefault(n.subject, []).append(n)
    for sub in SUBJECTS:
        group = by_sub.get(sub["key"], [])
        if not group:
            continue
        while True:
            with_parts = [n for n in group if n.parts]
            if not with_parts:
                break
            first = {n.parts[0] for n in with_parts}
            if len(first) != 1:
                break
            seg = first.pop()
            share = len(with_parts) / len(group)
            if norm_key(seg) == norm_key(sub["name"]) or share > 0.9:
                for n in with_parts:
                    n.parts = n.parts[1:]
            else:
                break
    # Titles, slugs, urls, order
    for sub in SUBJECTS:
        group = by_sub.get(sub["key"], [])
        used = set()
        for n in sorted(group, key=lambda n: (natural(n.parts[-1]) if n.parts else [], natural(n.stem))):
            base = my_slug(n.title)
            slug = base
            i = 2
            while slug in used:
                slug = "%s-%d" % (base, i)
                i += 1
            used.add(slug)
            n.slug = slug
            n.url = url_path("n", sub["key"], slug)
            n.old_url = url_path("content", *n.rel.split("/"))
        for n in group:
            n.order = (natural(n.parts[-1]) if n.parts else [], natural(n.stem))
        group.sort(key=lambda n: n.order)
    return notes


def load_bodies(notes):
    for n in notes:
        text = read(n.path)
        text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
        n.body = text
        n.words = len(re.findall(r"\w+", text))


# --------------------------------------------------------------------------- #
# Indexes for link resolution
# --------------------------------------------------------------------------- #

class Site:
    def __init__(self, notes):
        self.notes = notes
        self.by_path = {}
        self.by_name = {}
        self.generated = {}
        for n in notes:
            self.by_path[norm_key_path(n.rel)] = n
            for key in {norm_key(n.title), norm_key(n.stem)}:
                self.by_name.setdefault(key, []).append(n)
        for g in GENERATED:
            g["url"] = url_path(g["key"])
            self.generated[norm_key(g["title"])] = g
            self.by_name.setdefault(norm_key(g["title"]), []).append(g)
        self.unresolved = {}
        self.attachments = {}
        self.exact = {}
        for dirpath, dirnames, filenames in os.walk(CONTENT):
            for fn in filenames:
                if fn.endswith(".md"):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, CONTENT)
                self.exact.setdefault(fn, []).append(rel)
                self.attachments.setdefault(norm_key(os.path.splitext(fn)[0]), []).append(rel)
                self.attachments.setdefault(norm_key(fn), []).append(rel)

    # -- links ------------------------------------------------------------- #
    def resolve(self, target, from_note):
        target = target.strip().rstrip("\\").strip()
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            target = target.strip()
        if not target:
            return ("#" + anchor_id(anchor), None) if anchor else None
        note = self.by_path.get(norm_key_path(target))
        if note is None:
            cands = self.by_name.get(norm_key(os.path.basename(target.replace("\\", "/"))))
            if cands:
                note = self._prefer(cands, from_note)
        if note is None:
            cands = self.by_name.get(norm_key(target))
            if cands:
                note = self._prefer(cands, from_note)
        if note is None:
            return None
        url = note["url"] if isinstance(note, dict) else note.url
        if anchor:
            url += "#" + anchor_id(anchor)
        return (url, note)

    @staticmethod
    def _prefer(cands, from_note):
        if len(cands) == 1:
            return cands[0]
        for c in cands:
            if not isinstance(c, dict) and from_note and c.subject == from_note.subject:
                return c
        return cands[0]

    # -- attachments ------------------------------------------------------- #
    def resolve_file(self, name, from_note):
        name = name.strip().rstrip("\\").strip()
        base = name.replace("\\", "/").split("/")[-1]
        for table, key in ((self.exact, base), (self.attachments, norm_key(base)),
                           (self.attachments, norm_key(os.path.splitext(base)[0]))):
            hits = table.get(key)
            if hits:
                if from_note:
                    for h in hits:
                        if h.split(os.sep)[0] == subject_dir(from_note.subject):
                            return h
                return hits[0]
        return None


def subject_dir(key):
    for s in SUBJECTS:
        if s["key"] == key:
            return s["dir"].split("/")[0]
    return ""


def norm_key_path(p):
    return re.sub(r"\s+", " ", p.replace("\\", "/").strip().lower())


def anchor_id(anchor):
    anchor = anchor.strip()
    if anchor.startswith("^"):
        return anchor[1:].strip()
    return my_slug(anchor)


# --------------------------------------------------------------------------- #
# Markdown rendering
# --------------------------------------------------------------------------- #


def _balance(s):
    for marker in ("**", "=="):
        if s.count(marker) % 2:
            i = s.rfind(marker)
            s = s[:i] + s[i + len(marker):]
    return s


def tidy(text):
    """Repair half-written markdown in the notes.

    The notes are hand written, so a line sometimes carries an opening ** with
    no closing one, a heading written as "# # Title", a heading marker inside a
    list item, or "****text****". Left alone those print as literal asterisks
    and hashes on the page, so the stray marker is dropped here rather than
    edited in the note.
    """
    out = []
    for ln in text.split("\n"):
        m = re.match(r"^(\s*(?:>\s*)*)(.*)$", ln)
        prefix, body = m.group(1), m.group(2)
        if body.startswith("#"):
            hm = re.match(r"^(#{1,6})\s*#*\s*(.*)$", body)
            if hm:
                body = (hm.group(1) + " " + hm.group(2).strip()) if hm.group(2).strip() else ""
        lm = re.match(r"^([-*+]\s+)#{1,6}\s+(.*)$", body)
        if lm:
            body = lm.group(1) + lm.group(2)
        if not re.match(r"^\s*\*{3,}\s*$", body):
            body = re.sub(r"\*{3,}", "**", body)
        # "v## Heading" is a heading with a stray character in front of it
        vm = re.match(r"^([A-Za-z])#{2,}\s+(.*)$", body)
        if vm:
            body = "## " + vm.group(2)
        # stray ## in the middle of a line
        body = re.sub(r"(?<=\w)#{2,}", "", body)
        # stray __ or _ left before punctuation
        body = re.sub(r"(?<=\w)_{1,2}(?=[),.;:!?])", "", body)
        # a leading asterisk that markdown would turn into a bullet
        body = re.sub(r"^(\s*)\*(?=[!?.,:;)\]])", r"\1\\*", body)
        if body.lstrip().startswith("|"):
            body = "|".join(_balance(c) for c in body.split("|"))
        else:
            body = _balance(body)
        if body.count("`") % 2:
            # a code span left open: the stray backtick would print literally
            i = body.rfind("`")
            body = body[:i] + body[i + 1:]
        if re.match(r"^\s*\*\s*$", body):
            body = ""
        # a heading straight after a table row or a paragraph is swallowed by
        # the block above it, so give it the blank line it needs
        if (body.startswith("#") and not ln.startswith((" ", "\t", ">"))
                and out and out[-1].strip()):
            out.append("")
        out.append(prefix + body)
    return "\n".join(out)


CALLOUT_RE = re.compile(r"^>\s*\[!([A-Za-z]+)\]([+-]?)\s*(.*)$")
CALLOUT_LABEL = {
    "tip": "Tip", "note": "Note", "info": "Info", "warning": "Warning",
    "question": "Question", "answer": "Answer", "example": "Example",
    "quote": "Quote", "danger": "Danger", "success": "Success", "todo": "To do",
}

FENCE_RE = re.compile(r"^([ \t]*)(`{3,}|~{3,})([^\n]*)\n(.*?)\n\1\2[ \t]*$", re.S | re.M)
CODE_RE = re.compile(r"(`+)([^\n]+?)\1")
EMBED_RE = re.compile(r"!\[\[([^\]\n]+?)\]\]")
LINK_RE = re.compile(r"(?<!!)\[\[([^\]\n]+?)\]\]")
TASK_RE = re.compile(r"^(\s*)[-*+]\s+\[([ xX])\]\s+", re.M)
HILITE_RE = re.compile(r"==([^=\n][^\n]*?)==")
BLOCKREF_RE = re.compile(r"(?<=\S)[ \t]?\^([A-Za-z0-9-]+)[ \t]*$", re.M)


class Renderer:
    def __init__(self, site):
        self.site = site
        self.stash = {}
        self.unresolved = {}

    # -- placeholders ------------------------------------------------------ #
    def put(self, html):
        token = "\u0000B%d\u0000" % len(self.stash)
        self.stash[token] = html
        return token

    def restore(self, text):
        for token, html in self.stash.items():
            text = text.replace(token, html)
            text = text.replace("<p>%s</p>" % token, html)
        self.stash.clear()
        return text

    # -- main -------------------------------------------------------------- #
    def render(self, text, note):
        text = text.replace("\r\n", "\n")
        text = self.callouts(text, note)
        text = self.code(text)
        text = tidy(text)
        text = self.embeds(text, note)
        text = self.links(text, note)
        text = BLOCKREF_RE.sub(lambda m: self.put(' <a id="%s"></a>' % m.group(1)), text)
        text = TASK_RE.sub(lambda m: "%s- %s " % (
            m.group(1),
            '<input type="checkbox" disabled%s>' % (" checked" if m.group(2).lower() == "x" else "")),
            text)
        text = HILITE_RE.sub(lambda m: "<mark>%s</mark>" % m.group(1), text)
        text = self.restore(text)

        md = markdown.Markdown(
            extensions=["extra", "sane_lists", "nl2br", "toc"],
            extension_configs={"toc": {"slugify": my_slug}},
        )
        html = md.convert(text)
        html = re.sub(r"<p>\s*(<a id=\"[^\"]+\"></a>)\s*</p>", r"\1", html)
        html = re.sub(r"<h1([ >])", r"<h2\1", html).replace("</h1>", "</h2>")
        # links to local files on his own machine cannot work on a website
        html = re.sub(r'<a href="file:[^"]*"[^>]*>(.*?)</a>',
                      r'<span class="unpublished" title="Local path on your own computer">\1</span>', html)
        html = re.sub(r"<p>\s*</p>\n?", "", html)
        html = re.sub(r"</(em|strong|mark)>\*", r"</\1>", html)
        html = re.sub(r"<p>\s*#+\s*</p>", "", html)
        html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
        return html, toc_from(md.toc_tokens)

    # -- stages ------------------------------------------------------------ #
    def code(self, text):
        def repl(m):
            return self.put("<pre><code>%s</code></pre>" % esc(m.group(4)))

        def inline(m):
            return self.put("<code>%s</code>" % esc(m.group(2)))

        text = FENCE_RE.sub(repl, text)
        return CODE_RE.sub(inline, text)

    def uncode(self, text):
        return text

    def callouts(self, text, note):
        lines = text.split("\n")
        out, i = [], 0
        while i < len(lines):
            m = CALLOUT_RE.match(lines[i])
            if not m:
                out.append(lines[i])
                i += 1
                continue
            kind = m.group(1).lower()
            fold = m.group(2) == "-"
            title = m.group(3).strip()
            i += 1
            body = []
            while i < len(lines):
                ln = lines[i]
                if ln.startswith(">"):
                    body.append(re.sub(r"^>\s?", "", ln))
                    i += 1
                elif ln.strip() == "" and i + 1 < len(lines) and lines[i + 1].startswith(">"):
                    body.append("")
                    i += 1
                else:
                    break
            inner = self.sub_render("\n".join(body), note)
            label = title or CALLOUT_LABEL.get(kind, kind.title())
            label_html = HILITE_RE.sub(lambda mm: "<mark>%s</mark>" % mm.group(1), esc(label))
            if fold:
                block = ('<details class="callout callout-%s"><summary class="callout-title">%s</summary>%s</details>'
                         % (kind, label_html, inner))
            else:
                block = ('<div class="callout callout-%s"><p class="callout-title">%s</p>%s</div>'
                         % (kind, label_html, inner))
            out.append("")
            out.append(self.put(block))
            out.append("")
        return "\n".join(out)

    def sub_render(self, text, note):
        sub = Renderer(self.site)
        html, _ = sub.render(text, note)
        return html

    def embeds(self, text, note):
        def repl(m):
            raw = m.group(1)
            target, _, label = raw.partition("|")
            target = target.strip().rstrip("\\")
            label = (label or target).strip()
            frag = ""
            if "#" in target:
                target, frag = target.split("#", 1)
                frag = "#" + frag
            rel = self.site.resolve_file(target, note)
            if rel is None:
                self.unresolved[target] = self.unresolved.get(target, 0) + 1
                return self.put('<span class="embed-missing">Missing file: %s</span>' % esc(label))
            url = file_url(rel) + frag
            if target.lower().endswith(".pdf"):
                return self.put('<a class="pdf-embed" href="%s" target="_blank" rel="noopener">'
                                '<span class="pdf-icon">PDF</span> %s</a>' % (url, esc(label)))
            return self.put('<img src="%s" alt="%s" loading="lazy">' % (url, esc(label)))

        return EMBED_RE.sub(repl, text)

    def links(self, text, note):
        def repl(m):
            raw = m.group(1)
            target, _, label = raw.partition("|")
            target = target.strip().rstrip("\\")
            label = (label or target.split("#")[-1] or target).strip().rstrip("\\")
            hit = self.site.resolve(target, note)
            if hit is None:
                # a link to a file that lives in the repo (PDFs mostly)
                base, _, frag = target.partition("#")
                if re.search(r"\.(pdf|png|jpe?g|gif|svg|webp|zip)$", base.strip(), re.I):
                    rel = self.site.resolve_file(base, note)
                    if rel is not None:
                        url = file_url(rel) + (("#" + frag) if frag else "")
                        return self.put('<a class="pdf-link" href="%s" target="_blank" rel="noopener">%s</a>'
                                        % (url, esc(label)))
                self.unresolved[target] = self.unresolved.get(target, 0) + 1
                return self.put('<span class="unpublished" title="This note is not published on the site yet">%s</span>'
                                % esc(label))
            url, dest = hit
            return self.put('<a href="%s">%s</a>' % (url, esc(label)))

        return LINK_RE.sub(repl, text)


def toc_from(tokens, level=0):
    out = []
    for t in tokens:
        if t["level"] <= 3:
            out.append(t)
        out.extend(toc_from(t.get("children", []), level + 1))
    return out


# --------------------------------------------------------------------------- #
# Page shell
# --------------------------------------------------------------------------- #

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<link rel="stylesheet" href="{base}/assets/css/style.css">
<link rel="stylesheet" href="{base}/assets/css/theme-b.css">
<script data-goatcounter="https://m28-notes.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
<header class="topbar">
  <nav class="main-nav" aria-label="Main navigation">
    <a class="nav-home" href="{base}/">Home</a>
{menus}
  </nav>
  <div class="search" role="search">
    <input id="search-input" type="search" placeholder="Search notes" autocomplete="off"
           aria-label="Search notes" spellcheck="false">
    <div id="search-results" class="search-results" hidden></div>
  </div>
</header>
"""

FOOT = """<script src="{base}/assets/site.js" defer></script>
<script>window.SITE_BASE="{base}";</script>
</body>
</html>
"""

KATEX = """<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
        onload="window.notesMath && window.notesMath()"></script>
"""


def menu_html(site, current_subject=None, current_url=""):
    out = []
    for sub in SUBJECTS:
        group = [n for n in site.notes if n.subject == sub["key"]]
        if not group:
            continue
        active = sub["key"] == current_subject
        items, last_group = [], None
        for n in group:
            if n.group != last_group:
                last_group = n.group
                if n.group:
                    items.append('<span class="menu-sub">%s</span>' % esc(n.group))
            cls = "note-link" + (" active" if n.url == current_url else "")
            items.append('<a class="%s" href="%s">%s</a>' % (cls, n.url, esc(n.title)))
        out.append(
            '<div class="menu%s"><button type="button" class="menu-btn" aria-expanded="false">%s'
            ' <span class="caret">\u25be</span></button><div class="menu-list">%s'
            '<a class="note-link menu-all" href="%s">All %s notes \u2192</a></div></div>'
            % (" has-active" if active else "", esc(sub["name"]), "".join(items),
               url_path("s", sub["key"]), esc(sub["name"])))
    return "\n".join(out)


def page(title, body, site, current_subject=None, current_url="", desc="", toc=None,
         is_home=False, bare=False, math=False):
    head = HEAD.format(title=esc(title), desc=esc(desc or SITE_TITLE), base=BASE,
                       menus=menu_html(site, current_subject, current_url))
    if is_home:
        main = '<div class="workspace is-home"><main class="document">%s</main></div>' % body
    elif bare:
        main = '<div class="workspace is-home"><main class="document">%s</main></div>' % body
    else:
        if not toc:
            # no headings in this note: drop the panel rather than show an empty one
            main = '<div class="workspace no-toc"><main class="document">%s</main></div>' % body
        else:
            main = ('<div class="workspace"><main class="document">%s</main>'
                    '<aside class="toc"><div class="toc-resizer" role="separator" aria-orientation="vertical"'
                    ' aria-label="Drag to resize the note width" title="Drag to resize"></div>'
                    '<h3>On this page</h3><nav id="toc-list">%s</nav></aside></div>'
                    % (body, toc))
    return head + main + (KATEX if math else "") + FOOT.format(base=BASE)


def toc_html(tokens):
    if not tokens:
        return '<p class="toc-hint">No headings on this page.</p>'
    out = []
    for t in tokens:
        out.append('<a class="note-link toc-h%d" href="#%s">%s</a>'
                   % (min(t["level"], 3), t["id"], esc(unesc(re.sub(r"<[^>]+>", "", t["name"])))))
    return "".join(out)


# --------------------------------------------------------------------------- #
# Build steps
# --------------------------------------------------------------------------- #

def rmtree(path):
    for _ in range(4):
        if not os.path.exists(path):
            return
        shutil.rmtree(path, ignore_errors=True)
        if os.path.exists(path):
            time.sleep(0.2)


def clean_outputs():
    pass


def build_notes(site):
    for n in site.notes:
        r = Renderer(site)
        html, toc = r.render(n.body, n)
        for target, count in r.unresolved.items():
            site.unresolved.setdefault(target, 0)
            site.unresolved[target] += count
        n.html = html
        n.toc = toc


def note_page(site, note):
    sub = next(s for s in SUBJECTS if s["key"] == note.subject)
    group = [n for n in site.notes if n.subject == note.subject]
    idx = group.index(note)
    prev_n = group[idx - 1] if idx > 0 else None
    next_n = group[idx + 1] if idx < len(group) - 1 else None
    crumbs = ['<a href="%s/">Home</a>' % BASE, '<a href="%s">%s</a>' % (url_path("s", sub["key"]), esc(sub["name"]))]
    if note.group:
        crumbs.append(esc(note.group))
    nav = ['<nav class="breadcrumb">%s</nav>' % " <span>/</span> ".join(crumbs)]
    body = ['<h1 class="note-title">%s</h1>' % esc(note.title), "".join(nav), note.html]
    links = []
    if prev_n:
        links.append('<a class="prev" href="%s"><span>Previous</span>%s</a>' % (prev_n.url, esc(prev_n.title)))
    if next_n:
        links.append('<a class="next" href="%s"><span>Next</span>%s</a>' % (next_n.url, esc(next_n.title)))
    if links:
        body.append('<nav class="note-nav">%s</nav>' % "".join(links))
    return page("%s | %s" % (note.title, SITE_TITLE), "\n".join(body), site,
                current_subject=note.subject, current_url=note.url,
                desc="%s notes: %s" % (sub["name"], note.title),
                toc=toc_html(note.toc) if note.toc else None, math=True)


def home_page(site):
    cards = []
    for sub in SUBJECTS:
        group = [n for n in site.notes if n.subject == sub["key"]]
        if not group:
            continue
        prev, last = [], None
        for n in group:
            if n.group != last:
                last = n.group
                if n.group:
                    prev.append('<div class="psub">%s</div>' % esc(n.group))
            prev.append('<span class="plink">%s</span>' % esc(n.title))
        cards.append(
            '<a class="card" href="%s"><h3>%s</h3><span class="count">%d notes</span>'
            '<span class="blurb">%s</span><div class="preview">%s</div></a>'
            % (url_path("s", sub["key"]), esc(sub["name"]), len(group), esc(sub["blurb"]),
               "".join(prev)))
    body = ('<div class="home"><h1>My Notes</h1>'
            '<p class="home-hint">Hover a card to preview its topics, or open it for the full list.</p>'
            '<div class="card-grid">%s</div>'
            '<p class="home-links"><a href="%s/study-orders/">Study orders</a> \u00b7 '
            '<a href="%s/review-register/">Review register</a> \u00b7 '
            '<a href="%s/coverage/">Coverage</a></p></div>' % ("".join(cards), BASE, BASE, BASE))
    return page("Home | %s" % SITE_TITLE, body, site, is_home=True,
                desc="Study notes: OOPs, DBMS, SQL, OS, CN, Spring Boot, system design, projects and DSA.")


def subject_page(site, sub):
    group = [n for n in site.notes if n.subject == sub["key"]]
    rows, last, open_list = [], None, False
    for n in group:
        if n.group != last:
            if open_list:
                rows.append("</ul>")
                open_list = False
            last = n.group
            if n.group:
                rows.append('<h2 class="home-sub">%s</h2>' % esc(n.group))
            rows.append('<ul class="home-list">')
            open_list = True
        rows.append('<li><a href="%s">%s</a></li>' % (n.url, esc(n.title)))
    if open_list:
        rows.append("</ul>")
    body = ('<div class="home topics-page">'
            '<p><a class="back-link" href="%s/">&larr; All subjects</a></p>'
            '<h1>%s</h1><p class="home-hint">%s \u00b7 %d notes</p>%s</div>'
            % (BASE, esc(sub["name"]), esc(sub["blurb"]), len(group), "".join(rows)))
    return page("%s | %s" % (sub["name"], SITE_TITLE), body, site,
                current_subject=sub["key"], bare=True, desc="%s notes" % sub["name"])


def study_orders_page(site):
    out = ['<div class="home topics-page">',
           '<p><a class="back-link" href="%s/">&larr; All subjects</a></p>' % BASE,
           '<h1>00 Study topic orders</h1>',
           '<p class="home-hint">Every subject in the order the notes are numbered, '
           'with the guide page that explains that order. Built from the repo on %s.</p>' % BUILT]
    for sub in SUBJECTS:
        group = [n for n in site.notes if n.subject == sub["key"]]
        if not group:
            continue
        out.append('<h2 class="home-sub"><a href="%s">%s</a></h2>' % (url_path("s", sub["key"]), esc(sub["name"])))
        guide = None
        for n in group:
            low = n.title.lower()
            if "learning order" in low or low == "study order" or low.endswith("order"):
                guide = n
                break
        if guide:
            out.append('<p class="order-guide">Start with <a href="%s">%s</a></p>' % (guide.url, esc(guide.title)))
        last = None
        for n in group:
            if n.group != last:
                last = n.group
                if n.group:
                    out.append('<div class="order-sub">%s</div>' % esc(n.group))
            out.append('<div class="order-item"><a href="%s">%s</a></div>' % (n.url, esc(n.title)))
    out.append("</div>")
    return page("00 Study topic orders | %s" % SITE_TITLE, "".join(out), site, bare=True,
                desc="Study order for every subject")


def coverage_page(site):
    rows = []
    for sub in SUBJECTS:
        group = [n for n in site.notes if n.subject == sub["key"]]
        if not group:
            continue
        groups = []
        for n in group:
            if n.group and n.group not in groups:
                groups.append(n.group)
        last = group[-1]
        pdfs = [n for n in group if "![[[" in n.body and ".pdf" in n.body]
        rows.append(
            '<tr><td><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%s</td><td><a href="%s">%s</a></td></tr>'
            % (url_path("s", sub["key"]), esc(sub["name"]), len(group), len(groups),
               esc(", ".join(groups) or "\u2014"), last.url, esc(last.title)))
    unpub = sorted(site.unresolved.items(), key=lambda kv: -kv[1])
    unpub_html = "".join('<li><code>%s</code> <span class="count">%d link%s</span></li>'
                         % (esc(t), c, "" if c == 1 else "s") for t, c in unpub if t)
    body = ['<div class="home topics-page">',
            '<p><a class="back-link" href="%s/">&larr; All subjects</a></p>' % BASE,
            '<h1>Fresher SDE coverage review - 2026-12-30</h1>',
            '<p class="home-hint">Generated from the notes published in this repo on %s. '
            'It counts what is here; it makes no claim about what you have studied.</p>' % BUILT,
            '<div class="table-wrap"><table><thead><tr><th>Subject</th><th>Notes</th>'
            '<th>Sections</th><th>Sections</th><th>Last note in order</th></tr></thead><tbody>',
            "".join(rows), "</tbody></table></div>",
            '<h2 class="home-sub">Links to notes that are not published here</h2>',
            '<p class="home-hint">These targets appear in your notes but have no page in the repo, '
            'so the site shows them as plain text instead of a dead link.</p>',
            '<ul class="plain-list">%s</ul>' % (unpub_html or "<li>None</li>"),
            "</div>"]
    return page("Fresher SDE coverage review - 2026-12-30 | %s" % SITE_TITLE, "".join(body), site,
                bare=True, desc="Coverage of the notes in this repo")


def register_page(site):
    out = ['<div class="home topics-page">',
           '<p><a class="back-link" href="%s/">&larr; All subjects</a></p>' % BASE,
           '<h1>Non-DSA review register</h1>',
           '<p class="home-hint">Every non-DSA note, grouped by subject. Tick a note when you can '
           'explain it without looking. Ticks are saved in this browser only.</p>',
           '<p class="register-progress" id="register-progress"></p>']
    for sub in SUBJECTS:
        if sub["key"] == "dsa":
            continue
        group = [n for n in site.notes if n.subject == sub["key"]]
        if not group:
            continue
        out.append('<h2 class="home-sub">%s</h2>' % esc(sub["name"]))
        out.append('<ul class="register-list">')
        for n in group:
            out.append('<li><label><input type="checkbox" class="register-box" data-key="%s">'
                       '<a href="%s">%s</a>%s</label></li>'
                       % (esc(n.rel), n.url, esc(n.title),
                          ' <span class="reg-sub">%s</span>' % esc(n.group) if n.group else ""))
        out.append("</ul>")
    out.append("</div>")
    return page("Non-DSA review register | %s" % SITE_TITLE, "".join(out), site, bare=True,
                desc="Review checklist for the non-DSA notes")


def redirect_stub(target, label):
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<title>Moved</title><link rel="canonical" href="%s">'
            '<meta http-equiv="refresh" content="0; url=%s">'
            '<meta name="robots" content="noindex"></head>'
            '<body><p>This note moved to <a href="%s">%s</a>.</p></body></html>'
            % (target, target, target, esc(label)))


def topics_shim(site):
    pairs = {s["name"]: url_path("s", s["key"]) for s in SUBJECTS}
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Topics</title>'
            '<meta name="robots" content="noindex"><script>'
            'var map=%s;var g=new URLSearchParams(location.search).get("g");'
            'location.replace(map[g]||"%s/");</script></head><body><p><a href="%s/">All subjects</a></p></body></html>'
            % (json.dumps(pairs), BASE, BASE))


def not_found_page(site):
    body = ('<div class="home"><h1>Not found</h1>'
            '<p class="home-hint">That page is not here. Try the search box, or start from '
            '<a href="%s/">the subjects</a>.</p></div>' % BASE)
    return page("Not found | %s" % SITE_TITLE, body, site, is_home=True)


def search_index(site):
    items = []
    for n in site.notes:
        text = re.sub(r"!\[\[[^\]]*\]\]", " ", n.body)
        text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
        text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
        text = re.sub(r"[#>*`_=|]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        items.append({"t": n.title, "u": n.url, "s": n.subject, "g": n.group, "x": text[:6000]})
    for g in GENERATED:
        items.append({"t": g["title"], "u": url_path(g["key"]), "s": "", "g": "", "x": g["blurb"]})
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main():
    if not os.path.isdir(CONTENT):
        sys.exit("content/ not found next to build.py")
    clean_outputs()
    notes = discover()
    load_bodies(notes)
    site = Site(notes)
    site.unresolved = {}
    build_notes(site)

    write(os.path.join(ROOT, "index.html"), home_page(site))
    write(os.path.join(ROOT, "404.html"), not_found_page(site))
    write(os.path.join(ROOT, "search.json"), search_index(site))
    write(os.path.join(ROOT, "topics", "index.html"), topics_shim(site))

    for sub in SUBJECTS:
        write(os.path.join(ROOT, "s", sub["key"], "index.html"), subject_page(site, sub))

    for n in notes:
        out = os.path.join(ROOT, "n", n.subject, n.slug, "index.html")
        write(out, note_page(site, n))
        # old /content/... URL keeps working
        old = os.path.join(CONTENT, *n.rel.split("/"), "index.html")
        write(old, redirect_stub(n.url, n.title))

    write(os.path.join(ROOT, "study-orders", "index.html"), study_orders_page(site))
    write(os.path.join(ROOT, "coverage", "index.html"), coverage_page(site))
    write(os.path.join(ROOT, "review-register", "index.html"), register_page(site))

    prune()
    print("notes: %d" % len(notes))
    print("unresolved link targets: %d" % len(site.unresolved))
    for t, c in sorted(site.unresolved.items(), key=lambda kv: -kv[1]):
        print("   %3d  %s" % (c, t))


if __name__ == "__main__":
    main()
