#!/usr/bin/env python3
import json
import subprocess
import sys
from xml.sax.saxutils import escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes {
        languages(first: 10) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
    }
  }
}
"""


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else "Ronin-d3v"
    result = subprocess.run(
        ["gh", "api", "graphql", "-f", f"login={login}", "-f", f"query={QUERY}"],
        check=True,
        capture_output=True,
        text=True,
    )
    user = json.loads(result.stdout)["data"]["user"]
    repos = user["repositories"]
    contributions = user["contributionsCollection"]
    language_bytes = {}
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            language_bytes[name] = language_bytes.get(name, 0) + edge["size"]
    top_languages = sorted(language_bytes.items(), key=lambda item: item[1], reverse=True)[:3]
    languages_text = ", ".join(name for name, _ in top_languages) or "—"
    metrics = [
        ("Repositories", repos["totalCount"]),
        ("Followers", user["followers"]["totalCount"]),
        ("Commits / year", contributions["totalCommitContributions"]),
        ("PRs / year", contributions["totalPullRequestContributions"]),
    ]
    rows = []
    y = 78
    for label, value in metrics:
        rows.append(f'  <text x="24" y="{y}" fill="#9ca3af" font-family="monospace" font-size="14">{escape(label)}</text>')
        rows.append(f'  <text x="456" y="{y}" text-anchor="end" fill="#e5e7eb" font-family="monospace" font-size="14" font-weight="bold">{value}</text>')
        y += 28
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 220" role="img" aria-labelledby="title desc">
  <title id="title">GitHub stats for {escape(login)}</title>
  <desc id="desc">Public repositories, followers, commits and pull requests</desc>
  <rect width="480" height="220" rx="12" fill="#0d1117" stroke="#30363d"/>
  <text x="24" y="38" fill="#e5e7eb" font-family="monospace" font-size="18" font-weight="bold" letter-spacing="2">ANNA · GITHUB</text>
  <line x1="24" y1="52" x2="456" y2="52" stroke="#9f1239" stroke-width="2"/>
{chr(10).join(rows)}
  <text x="24" y="196" fill="#9ca3af" font-family="monospace" font-size="13">Top languages</text>
  <text x="456" y="196" text-anchor="end" fill="#f4a7b9" font-family="monospace" font-size="13">{escape(languages_text)}</text>
</svg>
'''
    sys.stdout.write(svg)


if __name__ == "__main__":
    main()
