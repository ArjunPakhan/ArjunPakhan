"""Fetch verified merged PRs for a GitHub user via GraphQL.

Writes the schema consumed by generators/merged_prs.py:
  repo, owner, pr_number, title, url, merged_date (YYYY-MM-DD)
Only PRs with a non-null mergedAt are written.
"""
import json
import urllib.request

GRAPHQL_URL = "https://api.github.com/graphql"
QUERY = """
query($q: String!, $first: Int!) {
  search(query: $q, type: ISSUE, first: $first) {
    issueCount
    nodes {
      ... on PullRequest {
        number
        title
        url
        mergedAt
        repository { nameWithOwner }
      }
    }
  }
}
"""


def fetch_merged_prs(username, token, first=100):
    payload = {
        "query": QUERY,
        "variables": {"q": f"author:{username} is:pr is:merged -user:{username}", "first": first},
    }
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ArjunPakhan-profile",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise RuntimeError("; ".join(e.get("message", str(e)) for e in data["errors"]))
    nodes = (data.get("data", {}).get("search", {}).get("nodes") or [])
    prs = []
    for node in nodes:
        if not node or not node.get("mergedAt"):
            continue
        owner, repo = node["repository"]["nameWithOwner"].split("/", 1)
        prs.append({
            "repo": repo,
            "owner": owner,
            "pr_number": node["number"],
            "title": node["title"],
            "url": node["url"],
            "merged_date": node["mergedAt"][:10],
        })
    prs.sort(key=lambda p: (p["merged_date"], p["pr_number"]))
    return prs


def write_prs(path, prs):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(prs, f, indent=2, ensure_ascii=False)
        f.write("\n")
