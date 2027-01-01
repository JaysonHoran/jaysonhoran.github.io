"""Check published examples and render exact excerpts. Pass --write to rebuild index.html."""
import argparse
from html import escape
from pathlib import Path
import re
from cases import groups
from check import check, source

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/JaysonHoran/jaysonhoran.github.io"
WEB = "https://jaysonhoran.github.io/code/"
DESCRIPTION = ("Follow an invoice through posting, reconcile two trade ledgers or trace Toronto’s capital spending. "
               "Nine worked examples in SQL, Power Query, DAX and Python by Jayson M.S. Horan.")

# Colour a few token classes. Newlines, spacing and text stay exactly as in the source.
TOKEN = re.compile(r'''(?P<comment>--.*|//.*)|(?P<literal>"[^"]*"|'[^']*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>\b[a-zA-Z_][\w.]*\b)''')
KEYWORDS = set("""and as asc between by case create cross desc distinct else end from group having in is
    join left not null on or order over partition select then view when where with var return
    each error if let measure type def for range true false""".split())


def color(line):
    def markup(m):
        s = escape(m[0], quote=False)
        tag = m.lastgroup
        if tag == "word" and m[0].lower() not in KEYWORDS:
            if not line[m.end():].lstrip().startswith("("):
                return s
            tag = "call"
        return f'<span class="{tag}">{s}</span>'
    result, pos = [], 0
    for m in TOKEN.finditer(line):
        result.extend((escape(line[pos:m.start()], quote=False), markup(m)))
        pos = m.end()
    return "".join(result) + escape(line[pos:], quote=False)


def table(data):
    columns, *rows = data
    assert all(len(r) == len(columns) for r in rows)
    heading = "".join(f'<th scope="col">{escape(h)}</th>' for h in columns)
    body = "".join('<tr><th scope="row">' + escape(label) + '</th>' +
                   "".join(f'<td>{escape(cell)}</td>' for cell in values) + '</tr>' for label, *values in rows)
    return f'<table><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table>'


def excerpt(study, item, fragment):
    a, b = item.lines
    selected = source(study.source).splitlines()[a - 1:b]
    assert len(selected) == b - a + 1 and all(selected)
    # Hide common indentation visually without changing copied source text.
    pad = min(len(line) - len(line.lstrip()) for line in selected)
    def format_line(line):
        prefix = f'<span class="indent">{line[:pad]}</span>' if pad else ''
        return prefix + color(line[pad:])
    lines = "\n".join(f'<span class="line" data-n="{n}">{format_line(line)}</span>'
                      for n, line in enumerate(selected, a))
    label = f'{study.source} · Lines {a}–{b}'
    link = f'{REPO}/blob/main/{study.source}#L{a}-L{b}'
    return f'''<div class="example" data-fragment="{fragment}">
<div class="finding">
<div class="interpretation"><h3>{escape(item.heading)}</h3><p>{escape(item.note)}</p></div>
{table(item.table)}
</div>
<div class="listing">
<div class="file"><span>{label}</span><a class="source-line" href="{link}">View on GitHub ↗</a></div>
<pre aria-label="{label}"><code>{lines}</code></pre>
</div></div>'''


def make_study(study):
    topics, panels = [], []
    for i, item in enumerate(study.examples):
        slug = study.key if i == 0 else study.key + '-' + item.key
        topics.append(f'<a href="#{slug}" data-choice="{slug}">{escape(item.label)}</a>')
        panels.append(excerpt(study, item, slug).replace('<div class="example"', '<div class="example"' +
                                                       (f' id="{slug}"' if i else ''), 1))
    return f'''<section class="study" id="{study.key}" aria-label="{escape(study.name)}">
<div class="eyebrow">{escape(study.language)} &nbsp; / &nbsp; {escape(study.context)}</div>
<h2 tabindex="-1">{escape(study.title)}</h2>
<nav aria-label="{escape(study.name)} examples" class="choices">{''.join(topics)}</nav>
{chr(10).join(panels)}
<div class="actions">
<a class="project" href="../{study.project}">Open the project →</a>
<a href="../{study.source}" download>Download {study.language} ↓</a>
</div></section>'''


def render():
    index, options, sections = [], [], []
    for label, studies in groups:
        index.append(f'<div><div class="group">{escape(label)}</div>')
        options.append(f'<optgroup label="{escape(label)}">')
        for s in studies:
            index.append(f'<a href="#{s.key}" data-study="{s.key}">{escape(s.name)}<span>{s.language}</span></a>')
            options.append(f'<option value="{s.key}">{escape(s.name)} · {s.language}</option>')
            sections.append(make_study(s))
        options.append('</optgroup>')
        index.append('</div>')
    return f'''<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Code and results · Jayson M.S. Horan</title>
<meta name="author" content="Jayson M.S. Horan">
<meta name="description" content="{DESCRIPTION}">
<link rel="canonical" href="{WEB}">
<link rel="icon" href="../mark.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:title" content="Code and results · Jayson M.S. Horan">
<meta property="og:site_name" content="Jayson M.S. Horan">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:url" content="{WEB}">
<meta property="og:image" content="https://jaysonhoran.github.io/previews/code.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Jayson M.S. Horan. Code and results. SQL, Power Query, DAX and Python for accounting and financial analysis.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../portfolio.css">
<link rel="stylesheet" href="reader.css">
<script src="reader.js" defer></script>
</head>
<body class="codebook">
<a class="skip" href="#examples">Skip to examples</a>
<header id="top" class="masthead">
<div class="identity"><a class="brand" href="../"><img src="../mark.svg" width="37" height="37" alt="">Jayson M.S. Horan</a>
<a class="profile" href="https://www.linkedin.com/in/jayson-horan" rel="me noreferrer">LinkedIn <span aria-hidden="true">↗</span></a></div>
<nav aria-label="Portfolio"><a href="../">Portfolio</a><a href="../#skills">Browse by skill</a><a href="../about/">About</a></nav>
</header>
<main id="main">
<div class="rail">
<h1>Code and results</h1>
<nav class="catalogue" aria-label="Projects">{''.join(index)}</nav>
<label class="switcher" hidden><span>Project</span><select id="which">{''.join(options)}</select></label>
</div>
<div id="examples" tabindex="-1">
{chr(10).join(sections)}
<details id="reproduce"><summary>How I checked the results</summary>
<p>These tables show saved results. I ran the SQL queries in SQLite and the payment model in Python. I checked the Power Query and DAX figures independently in Python against the source rows. Figures are rounded for display.</p>
<p>Each excerpt links to the same lines in the complete file. To reproduce the checks, extract the <a href="{REPO}/archive/refs/heads/main.zip">source ZIP</a> and run <code>python -B code/build.py</code> from the repository folder with Python 3.10 or later. No additional packages are needed.</p>
</details>
</div>
</main>
<footer><span>Jayson M.S. Horan · Independent work</span><a href="../Jayson-Horan-Selected-Work.pdf">One-page portfolio (PDF)</a><a href="#top">Back to top ↑</a></footer>
</body>
</html>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    check()
    output = HERE / "index.html"
    html = render().encode("utf-8")
    if args.write:
        output.write_bytes(html)
    if output.read_bytes() != html:
        raise ValueError("The page differs from the checked examples. Review the source before rebuilding.")
    print("Verified nine studies, 27 examples and their source excerpts.")
