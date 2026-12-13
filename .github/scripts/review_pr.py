import os
import re
import subprocess
import requests
from google import genai
from google.genai import types

base_ref = os.environ.get("BASE_REF", "").strip()
if not base_ref or base_ref.startswith("-") or not re.fullmatch(r"[A-Za-z0-9._/-]+", base_ref):
    raise ValueError(f"Invalid BASE_REF: {base_ref!r}")

# 1. Grab the PR diff, excluding lockfiles and build artifacts
diff = subprocess.check_output(
    [
        "git", "diff", f"origin/{base_ref}...HEAD",
        "--", ".", ":!package-lock.json", ":!yarn.lock", ":!pnpm-lock.yaml", ":!*.min.js"
    ],
    text=True,
)

if not diff.strip():
    print("No reviewable code changes.")
    raise SystemExit(0)

# 2. Truncate cleanly by lines so lines aren't split mid-line
MAX_CHARS = 60_000
kept_lines = []
total_chars = 0
truncated = False

for line in diff.splitlines(keepends=True):
    if total_chars + len(line) > MAX_CHARS:
        truncated = True
        break
    kept_lines.append(line)
    total_chars += len(line)

safe_diff = "".join(kept_lines)
if truncated:
    safe_diff += "\n...[Diff truncated cleanly by line for size]...\n"

# 3. Send a single review request to Gemini with a 60s HTTP timeout (in ms)
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=60_000),
)
prompt = (
    "You are a senior software engineer reviewing a GitHub Pull Request.\n"
    "Analyze the diff below for:\n"
    "- Bugs, edge cases, and logic errors\n"
    "- Security vulnerabilities (hardcoded secrets, injection, auth flaws)\n"
    "- Performance bottlenecks\n\n"
    "Skip minor formatting nitpicks. Be concise, cite exact file names and line numbers, "
    "and suggest concrete fixes. If the diff looks clean, state that briefly.\n\n"
    "--- BEGIN DIFF ---\n"
    f"{safe_diff}"
    "--- END DIFF ---\n"
)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

# 4. Post the review as a PR comment
url = f"https://api.github.com/repos/{os.environ['REPO']}/issues/{os.environ['PR_NUMBER']}/comments"
headers = {
    "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    "Accept": "application/vnd.github+json",
}
requests.post(
    url,
    headers=headers,
    json={"body": f"### 🤖 Gemini PR Review\n\n{response.text}"},
    timeout=30,
).raise_for_status()