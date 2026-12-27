"""Collect anonymous, explicitly public GitHub REST data. Fail closed."""
from collections import Counter
from datetime import timedelta
import json
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

ORG = "Fugate-Labs"
SCOPE = "public-nonfork-projects-v1"
API = "https://api.github.com"


def pages(path, **params):
    for n in range(1, 1001):
        url = f"{API}/{path}?{urlencode(dict(params, per_page=100, page=n))}"
        request = Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Fugate-Labs-public-profile",
            "X-GitHub-Api-Version": "2022-11-28",
        })
        try:
            with urlopen(request, timeout=30) as response:
                batch = json.load(response)
            if not isinstance(batch, list):
                raise ValueError("Unexpected response")
        except (OSError, ValueError, TimeoutError):
            raise RuntimeError("Public collection failed; retaining previous snapshot") from None
        yield from batch
        if len(batch) < 100:
            return
    raise RuntimeError("Public collection pagination limit reached")


def eligible(repo):
    return (repo.get("visibility") == "public" and repo.get("private") is False
            and repo.get("owner", {}).get("login", "").casefold() == ORG.casefold()
            and repo.get("fork") is False and repo.get("name") != ".github")


def fetch(today):
    start = today - timedelta(days=29)
    projects, days = [], Counter()
    commits = merged = releases = stars = forks = 0
    for repo in pages(f"orgs/{ORG}/repos", type="public", sort="full_name"):
        if not eligible(repo):
            continue
        name = repo["name"]
        prefix = f"repos/{ORG}/{quote(name, safe='')}"
        project = dict(name=name, description=repo.get("description") or "",
                       language=repo.get("language") or "Other",
                       stars=int(repo["stargazers_count"]), forks=int(repo["forks_count"]),
                       archived=bool(repo["archived"]))
        projects.append(project)
        stars += project["stars"]
        forks += project["forks"]
        if repo.get("size", 0):
            for commit in pages(prefix + "/commits", since=f"{start}T00:00:00Z"):
                day = commit["commit"]["committer"]["date"][:10]
                if start.isoformat() <= day <= today.isoformat():
                    days[day] += 1
                    commits += 1
        for pr in pages(prefix + "/pulls", state="closed", sort="updated", direction="desc"):
            if pr["updated_at"][:10] < start.isoformat():
                break
            if pr.get("merged_at") and start.isoformat() <= pr["merged_at"][:10] <= today.isoformat():
                merged += 1
        for release in pages(prefix + "/releases"):
            published = release.get("published_at")
            if not release.get("draft") and published and start.isoformat() <= published[:10] <= today.isoformat():
                releases += 1
    return dict(scope=SCOPE, today=today.isoformat(), repos=len(projects), commits=commits,
                merged=merged, releases=releases, stars=stars, forks=forks,
                projects=sorted(projects, key=lambda p: (-p["stars"], p["name"])),
                daily=[days[(start + timedelta(days=i)).isoformat()] for i in range(30)])
