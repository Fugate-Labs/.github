"""Org dashboard and terminal using the original profile's decoding renderer."""
from collections import Counter
from html import escape
from board import Board

METRICS = (("PROJECT REPOS","repos"), ("COMMITS / 30D","commits"),
           ("MERGED PRS / 30D","merged"), ("RELEASES / 30D","releases"),
           ("STARS","stars"), ("FORKS","forks"))


def frame(b, body, desc):
    w, h, t = b.w, b.h, b.t
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(desc, quote=True)}">',
        f'<title>{escape(desc)}</title>', b.css(),
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        *body, *b.body, "</svg>", "",
    ])


def summary(d):
    return ("Fugate Labs public, non-fork project telemetry: " +
            "; ".join(f"{label}: {d[key]}" for label, key in METRICS) +
            ". Commit activity based on default-branch committer dates.")


def dashboard(d, wide, theme):
    w = 760 if wide else 480
    b = Board(w, 0, theme)
    t, acc = b.t, b.t["acc"]
    body = []
    b.text("FUGATE LABS  /  PUBLIC TELEMETRY", 22, 28, "sk", 10, fill=acc[0])
    b.text("PUBLIC PROJECTS", w-22, 28, "sk", 10, end=True, fill=t["mu"])
    columns = 3
    cw = (w-44)/columns
    for i, (label, key) in enumerate(METRICS):
        x, y = 22+(i%columns)*cw, 48+(i//columns)*68
        body.append(f'<rect x="{x}" y="{y}" width="{cw-8}" height="60" rx="6" fill="{t["line"]}" opacity=".22"/>')
        b.text(label, x+12, y+19, "lb", 9, fill=t["mu"])
        b.text(str(d[key]), x+12, y+44, "v", 18, fill=acc[i%len(acc)])
    y=212
    b.text("DEFAULT-BRANCH COMMITS  /  LAST 30 DAYS", 22, y, "sk", 10, fill=t["fg"])
    baseline=y+74
    bw=(w-44)/30
    top=max(d["daily"], default=0)
    for i,n in enumerate(d["daily"]):
        bar=max(2,54*n/max(top,1))
        x=22+i*bw
        color=acc[0] if n else t["line"]
        body.append(f'<rect class="b" x="{x:.2f}" y="{baseline-bar:.2f}" width="{bw-3:.2f}" height="{bar:.2f}" rx="2" fill="{color}" style="animation-delay:{.5+i*.025:.2f}s"/>')
    b.text("29 days ago",22,baseline+15,"n",9,fill=t["mu"])
    b.text("today",w-22,baseline+15,"n",9,end=True,fill=t["mu"])
    y=baseline+45
    b.text("PRIMARY LANGUAGES  /  REPOSITORY COUNT",22,y,"sk",10,fill=t["fg"])
    langs=Counter(p["language"] for p in d["projects"])
    if not langs:
        b.text("No public project repositories yet.",22,y+24,"s",11)
    x=22
    groups=langs.most_common()
    if len(groups)>6:
        groups=groups[:5]+[("Other",sum(v for _,v in groups[5:]))]
    for i,(lang,count) in enumerate(groups):
        label=f"{lang[:25]} {count}"
        width=len(label)*7+30
        if x+width>w-22:
            x=22; y+=21
        body.append(f'<circle cx="{x+4}" cy="{y+21}" r="3.5" fill="{acc[i%len(acc)]}"/>')
        b.text(label,x+13,y+25,"s",11,fill=t["fg"])
        x+=width
    b.h=y+49
    return frame(b,body,summary(d))


FOCUS = (
    ("measure0", "Internet measurement", "RIPE Atlas · public observability"),
    ("cloud0", "Cloud engineering", "Cost-aware infrastructure"),
    ("auto0", "Automation", "Workflows · infrastructure as code"),
)


def terminal(d, wide, theme):
    w=760 if wide else 480
    b=Board(w,0,theme)
    t,acc=b.t,b.t["acc"]
    body=[f'<rect x="1" y="1" width="{w-2}" height="30" rx="9" fill="{t["line"]}" opacity=".45"/>']
    for i,c in enumerate(("#ff5f57","#febc2e","#28c840")):
        body.append(f'<circle cx="{20+i*17}" cy="15" r="5" fill="{c}"/>')
    b.text("labs@fugate: ~", w/2, 19, "n", 9, mid=True)
    y=55
    b.text("labs@fugate:~$ show interfaces",22,y,"sk",10,fill=acc[0])
    for port,area,detail in FOCUS:
        y+=28
        b.text(port,22,y,"sk",10,fill=acc[1])
        b.text(area,111,y,"fv",10,fill=t["fg"])
        if wide:
            b.text(detail,300,y,"s",11)
        else:
            y+=17
            b.text(detail,111,y,"s",11)
    y+=35
    b.text("labs@fugate:~$ ls public-projects",22,y,"sk",10,fill=acc[0])
    for p in d["projects"][:6]:
        y+=25
        name=p["name"][:38 if wide else 28]
        b.text(name,22,y,"sk",10,fill=acc[2])
        b.text("archived" if p["archived"] else p["language"][:22], w-22,y,"s",11,end=True)
    if len(d["projects"])>6:
        y+=23
        b.text(f"+{len(d['projects'])-6} more on GitHub",22,y,"s",11)
    if not d["projects"]:
        y+=23
        b.text("No public projects yet.",22,y,"s",11)
    y+=29
    b.text("labs@fugate:~$ _",22,y,"sk",10,fill=acc[0])
    b.h=y+19
    return frame(b,body,"Fugate Labs engineering focus and public project directory.")
