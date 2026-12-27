#!/usr/bin/env python3
"""Generate public organization README and SVGs with stable cache hashes."""
import argparse
from datetime import date, datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import banner
import public_data
import render

ROOT=Path(__file__).resolve().parent.parent


def update(text, block, name):
    start,end=f"<!-- {name}:start -->",f"<!-- {name}:end -->"
    a,b=text.index(start),text.index(end)
    return text[:a+len(start)]+"\n"+block+"\n"+text[b:]


def picture(name, version, alt):
    stem="board-wide" if name=="board" else name
    return "\n".join(["<picture>",
        f'  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/{name}-narrow-dark.svg?v={version}">',
        f'  <source media="(max-width: 600px)" srcset="assets/{name}-narrow-light.svg?v={version}">',
        f'  <source media="(prefers-color-scheme: dark)" srcset="assets/{stem}-dark.svg?v={version}">',
        f'  <img src="assets/{stem}-light.svg?v={version}" alt="{escape(alt,quote=True)}" width="760">',
        "</picture>"])


def fixture(today):
    daily=[(i*7)%5 for i in range(30)]
    return dict(scope=public_data.SCOPE,today=today.isoformat(),repos=2,commits=sum(daily),merged=9,
        releases=3,stars=12,forks=2,daily=daily,
        projects=[dict(name="example-network",description="Synthetic fixture",language="Python",stars=12,forks=2,archived=False),
                  dict(name="example-cloud",description="Synthetic fixture",language="TypeScript",stars=0,forks=0,archived=False)])


def build(data, dest, theme="auto"):
    if data["scope"] != public_data.SCOPE or len(data["daily"]) != 30:
        raise ValueError("Invalid public snapshot")
    if any(not re.fullmatch(r"[A-Za-z0-9_.-]+",p["name"]) for p in data["projects"]):
        raise ValueError("Invalid project name")
    if sum(data["daily"])!=data["commits"] or len(data["projects"])!=data["repos"]:
        raise ValueError("Inconsistent public snapshot")
    out=dest/"assets"
    out.mkdir(parents=True,exist_ok=True)
    (out/"banner.svg").write_text(banner.banner(date.fromisoformat(data["today"]),theme))
    for color in ("light","dark"):
        for wide in (True,False):
            size="wide" if wide else "narrow"
            (out/f"board-{size}-{color}.svg").write_text(render.dashboard(data,wide,color))
            terminal="terminal" if wide else "terminal-narrow"
            (out/f"{terminal}-{color}.svg").write_text(render.terminal(data,wide,color))
    for p in out.glob("*.svg"):
        ET.parse(p)

    def version(pattern):
        h=hashlib.sha256()
        for p in sorted(out.glob(pattern)):
            h.update(p.read_bytes())
        return h.hexdigest()[:12]

    text=(ROOT/"profile/README.md").read_text()
    text=update(text,f'<img src="assets/banner.svg?v={version("banner.svg")}" alt="Fugate Labs" width="760">',"banner")
    text=update(text,picture("board",version("board-*.svg"),render.summary(data)),"board")
    text=update(text,picture("terminal",version("terminal*.svg"),"Fugate Labs engineering focus and public projects"),"terminal")
    text=update(text,f"Public telemetry refreshed {data['today']} UTC.","freshness")
    featured=""
    if any(p["name"]=="ripe-atlas-probes" for p in data["projects"]):
        featured=("## Featured project\n\n"
                  "[**RIPE Atlas probes on AWS**](https://github.com/Fugate-Labs/ripe-atlas-probes)\n\n"
                  "Distributed, IPv6-only software probes across US AWS regions, with cost-aware Spot infrastructure. "
                  "Explore the [public measurement dashboard](https://probes.fugate.dev).")
    text=update(text,featured,"featured")
    projects=[]
    for project in data["projects"]:
        name=project["name"]
        status=" · archived" if project["archived"] else ""
        description=escape(project["description"].replace("\n"," ").replace("\r"," "))
        projects.append(f'- <a href="https://github.com/Fugate-Labs/{name}"><strong>{name}</strong></a> — {description or "Public project"} <sub>{escape(project["language"])}{status}</sub>')
    text=update(text,"\n".join(projects) or "No public projects yet.","projects")
    (dest/"README.md").write_text(text)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--snapshot",type=Path,help="Verified public bootstrap snapshot")
    parser.add_argument("--theme",default="auto")
    args=parser.parse_args()
    today=datetime.now(timezone.utc).date()
    if args.fixture:
        if not args.output or ROOT in args.output.resolve().parents or ROOT==args.output.resolve():
            parser.error("Fixture renders must be outside the checkout")
        data=fixture(today)
    elif args.snapshot:
        data=json.loads(args.snapshot.read_text())
    else:
        data=public_data.fetch(today)
    build(data,args.output or ROOT/"profile",args.theme)


if __name__=="__main__":
    main()
