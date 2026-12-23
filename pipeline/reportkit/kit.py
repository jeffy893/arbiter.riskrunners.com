"""Report kit: one look for every report in the pipeline (light, warm, print-ready)."""
import base64
import html
import os
import shutil
import subprocess

E = html.escape

# Palette shared by charts and CSS
CREAM = "#fdfcfb"; INK = "#2d2d2d"; EARTH = "#8a7968"; BLUE = "#2E86AB"; GREEN = "#2e7d32"
RED = "#c62828"; GOLD = "#c9a227"; AMBER = "#e65100"; ORANGE = "#f57f17"; GREY = "#b9b1a8"; SAND = "#f4f1ed"; PURPLE = "#A23B72"

DEFAULT_PREPARED_BY = {"name": "", "org": "Prepared with the Grand Arbiter pipeline", "email": "", "links": []}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter',Helvetica,Arial,sans-serif;background:#fdfcfb;color:#2d2d2d;line-height:1.6;overflow-x:hidden}
.container{max-width:820px;margin:0 auto;padding:40px 32px;overflow:hidden;word-wrap:break-word;overflow-wrap:break-word}
@page{size:Letter;margin:16mm 14mm}
@media print{body{background:#fff}.container{padding:0;max-width:100%}.page-break{page-break-before:always}}
.logo{width:140px;margin-bottom:8px}
.report-header{text-align:center;padding-bottom:26px;border-bottom:2px solid #e8e4e0;margin-bottom:30px}
.report-header h1{font-size:2em;font-weight:800;color:#1a1a1a;letter-spacing:-.5px;margin-bottom:4px}
.subtitle{font-size:1.05em;color:#8a7968;font-weight:300}
.date{font-size:.82em;color:#999;margin-top:8px;letter-spacing:1px}
.private-tag{display:inline-block;background:#c62828;color:#fff;font-size:.7em;font-weight:700;padding:3px 10px;border-radius:3px;letter-spacing:2px;margin-top:10px}
h2{font-size:1.35em;font-weight:700;color:#1a1a1a;margin:34px 0 14px;padding-bottom:8px;border-bottom:1px solid #e8e4e0}
h3{font-size:1.05em;font-weight:600;color:#2E86AB;margin:22px 0 8px}
p{margin-bottom:11px;font-size:.94em}
ul,ol{margin:0 0 12px 22px;font-size:.93em}li{margin:3px 0}
table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-size:.84em;table-layout:fixed;word-wrap:break-word;overflow-wrap:break-word}
th{background:#f4f1ed;color:#5d4037;font-weight:600;text-align:left;padding:8px 10px;border-bottom:2px solid #d4c5b0}
td{padding:8px 10px;border-bottom:1px solid #e8e4e0;vertical-align:top}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.box{background:#f9f7f4;border:1px solid #e8e4e0;border-left:4px solid #2E86AB;border-radius:0 8px 8px 0;padding:14px 18px;margin:14px 0;overflow:hidden;word-wrap:break-word;overflow-wrap:break-word}
.box.warn{border-left-color:#f57f17}.box.good{border-left-color:#2e7d32}.box.bad{border-left-color:#c62828}
.box h4{font-size:.78em;letter-spacing:1.5px;text-transform:uppercase;color:#8a7968;margin-bottom:6px}
.box p{margin:0 0 6px;font-size:.9em}
.technique-box{background:#f9f7f4;border:1px solid #e8e4e0;border-left:4px solid #2E86AB;border-radius:0 8px 8px 0;padding:14px 18px;margin:12px 0;overflow:hidden}
.technique-box h4{color:#2E86AB;margin:0 0 6px;font-size:.95em}
.technique-box .source{font-size:.74em;color:#888;letter-spacing:1px;margin-bottom:6px}
.technique-box p{margin:0 0 6px;font-size:.88em;color:#555}
.precision-warning{background:#fff3e0;border:2px solid #ff9800;border-radius:8px;padding:16px 20px;margin-bottom:26px;overflow:hidden}
.precision-warning h3{color:#e65100;font-size:.88em;letter-spacing:1px;text-transform:uppercase;margin:0 0 8px}
.precision-warning p{font-size:.88em;color:#5d4037}
.inferred{display:inline-block;background:#ff9800;color:#fff;font-size:.66em;font-weight:700;padding:1px 6px;border-radius:3px;letter-spacing:.5px;vertical-align:middle}
.draft{display:inline-block;background:#8a7968;color:#fff;font-size:.66em;font-weight:700;padding:1px 6px;border-radius:3px;vertical-align:middle}
.eh-tag{display:inline-block;background:#2E86AB;color:#fff;font-size:.66em;font-weight:700;padding:1px 6px;border-radius:3px;letter-spacing:.5px;vertical-align:middle}
.zen-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0 18px}
.zen-card{background:#f9f7f4;border:1px solid #e8e4e0;border-radius:8px;padding:14px;text-align:center;overflow:hidden}
.zen-label{font-size:.72em;letter-spacing:1px;text-transform:uppercase;color:#8a7968;margin-bottom:4px}
.zen-score{font-size:1.9em;font-weight:800}
.zen-desc{font-size:.76em;color:#666;margin-top:4px}
.verdict{text-align:center;margin:6px 0 20px}.verdict .big{font-size:1.5em;font-weight:800}
.score-pursue{color:#2e7d32}.score-pray{color:#f57f17}.score-pass{color:#c62828}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0 20px}
.card{background:#f9f7f4;border:1px solid #e8e4e0;border-radius:8px;padding:12px 14px;word-wrap:break-word;overflow-wrap:break-word}
.card b{display:block;font-size:1.3em;font-weight:800;font-variant-numeric:tabular-nums}
.card span{display:block;line-height:1.35;font-size:.74em;color:#777}
.chart-container{text-align:center;margin:16px 0 22px}
.chart-container img{max-width:100%;height:auto;border:1px solid #e8e4e0;border-radius:6px}
.chart-caption{font-size:.76em;color:#888;margin-top:6px;font-style:italic}
blockquote{margin:12px 0;padding:10px 16px;border-left:4px solid #c9a227;background:#f9f7f4;font-style:italic}
blockquote cite{display:block;font-style:normal;font-size:.8em;color:#888;margin-top:4px}
.g-pos{color:#2e7d32;font-weight:700}.g-neg{color:#c62828;font-weight:700}
.report-footer{margin-top:40px;padding-top:20px;border-top:2px solid #e8e4e0;text-align:center;font-size:.85em;color:#666}
.report-footer .name{font-weight:700;color:#1a1a1a;font-size:1.05em}
.report-footer a{color:#2E86AB;text-decoration:none}
.disclaimer{font-size:.78em;color:#888;background:#f9f7f4;border-radius:6px;padding:12px 16px;margin-top:26px}
.rcard{border:1px solid #d4c5b0;border-radius:8px;padding:14px 18px;margin:0 0 16px;page-break-inside:avoid;background:#fff}
.rcard .mv{font-size:.72em;letter-spacing:1.5px;text-transform:uppercase;color:#8a7968}
.rcard h3{margin:2px 0 8px;color:#1a1a1a}
.rcard .lbl{font-size:.72em;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#2E86AB;margin-top:8px}
.rcard p,.rcard li{font-size:.88em}
.zen-grid,.cards,.box,.technique-box,.chart-container,blockquote,.verdict,tr{page-break-inside:avoid}
@media(max-width:640px){.container{padding:22px 16px}.zen-grid,.cards{grid-template-columns:1fr 1fr}.report-header h1{font-size:1.5em}}
"""


def money(x):
    return ("-$" if x < 0 else "$") + "{:,.0f}".format(abs(x))


def pct(x):
    return "%d%%" % round(100 * x)


def inf(stated):
    return "" if stated else ' <span class="inferred">INFERRED</span>'


def img(path, alt, cls=None):
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    c = ' class="%s"' % cls if cls else ""
    return '<img%s src="data:image/png;base64,%s" alt="%s">' % (c, b64, E(alt))


def chart(path, alt, caption):
    return '<div class="chart-container">%s<div class="chart-caption">%s</div></div>' % (img(path, alt), E(caption))


def small_logo(src, out_dir):
    """Copy a downscaled logo into out_dir/images so reports embed a small file."""
    if not src or not os.path.exists(src):
        return None
    from PIL import Image
    im = Image.open(src)
    im.thumbnail((420, 420))
    os.makedirs(os.path.join(out_dir, "images"), exist_ok=True)
    path = os.path.join(out_dir, "images", "logo.png")
    im.save(path, optimize=True)
    return path


def header(title, subtitle, dateline, logo_path=None, private=True):
    logo = img(logo_path, "logo", "logo") if logo_path and os.path.exists(logo_path) else ""
    tag = '<div class="private-tag">PRIVATE &amp; CONFIDENTIAL</div>' if private else ""
    return ('<div class="report-header">%s<h1>%s</h1><div class="subtitle">%s</div><div class="date">%s</div>%s</div>'
            % (logo, E(title), E(subtitle), dateline, tag))


def prepared_by(meta):
    p = dict(DEFAULT_PREPARED_BY)
    p.update(meta.get("prepared_by") or {})
    return p


def footer(p):
    parts = ['<div class="report-footer">']
    if p.get("name"):
        parts.append('<div class="name">%s</div>' % E(p["name"]))
    if p.get("org"):
        parts.append("<div>%s</div>" % E(p["org"]))
    if p.get("email"):
        parts.append('<div><a href="mailto:%s" target="_blank" rel="noopener noreferrer">%s</a></div>' % (E(p["email"]), E(p["email"])))
    links = p.get("links") or []
    if links:
        parts.append("<div>%s</div>" % " | ".join('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (E(u), E(t)) for t, u in links))
    parts.append('<div style="margin-top:6px;font-size:.85em;color:#999">Method: <a href="https://arbiter.riskrunners.com" target="_blank" rel="noopener noreferrer">arbiter.riskrunners.com</a></div></div>')
    return "".join(parts)


def page(title, body):
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            "<title>%s</title><style>%s</style></head><body><div class=\"container\">%s</div></body></html>" % (E(title), CSS, body))


def write(out_dir, name, html_text, pdf=True):
    path = os.path.join(out_dir, name + ".html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html_text)
    made = [path]
    if pdf:
        wp = shutil.which("weasyprint")
        if wp:
            subprocess.run([wp, path, os.path.join(out_dir, name + ".pdf")], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            made.append(os.path.join(out_dir, name + ".pdf"))
    return made


def zen(z):
    """3zen block. z = {sense, cents, scents, stated, why:{...}}."""
    total = z["sense"] + z["cents"] + z["scents"]
    action = "Pass" if total < 22 else ("Pray" if total <= 26 else "Pursue")
    cls = {"Pass": "score-pass", "Pray": "score-pray", "Pursue": "score-pursue"}[action]
    cards = ""
    for key, lab in (("sense", "S-E-N-S-E · Logical"), ("cents", "C-E-N-T-S · Financial"), ("scents", "S-C-E-N-T-S · Gut")):
        v = z[key]
        c = "score-pursue" if v >= 8 else ("score-pray" if v >= 6 else "score-pass")
        cards += '<div class="zen-card"><div class="zen-label">%s</div><div class="zen-score %s">%d</div><div class="zen-desc">%s</div></div>' % (
            lab, c, v, E(z.get("why", {}).get(key, "")))
    block = '<div class="zen-grid">%s</div><div class="verdict"><span class="big %s">%d / 30 · %s</span>%s</div>' % (
        cards, cls, total, action.upper(), inf(z.get("stated", False)))
    return total, action, block
