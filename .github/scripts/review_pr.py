import os
import subprocess
import requests
from google import genai

# 1. Grab the PR diff, excluding lockfiles and build artifacts
diff = subprocess.check_output(
    [
        "git", "diff", f"origin/{os.environ['BASE_REF']}...HEAD",
        "--", ".", ":!package-lock.json", ":!yarn.lock", ":!pnpm-lock.yaml", ":!*.min.js"
    ],
    text=True,
)

if not diff.strip():
    print("No reviewable code changes.")
    exit(0)

# Trim extremely large diffs so you stay within free-tier token limits
MAX_CHARS = 60_000
if len(diff) > MAX_CHARS:
    diff = diff[:MAX_CHARS] + "\n\n...[Diff truncated for size]..."

# 2. Send a single review request to Gemini
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
prompt = f"""You are a senior software engineer reviewing a GitHub Pull Request.
Analyze the git diff below for:
- Bugs, edge cases, and logic errors
- Security vulnerabilities (hardcoded secrets, injection, auth flaws)
- Performance bottlenecks

Skip minor formatting nitpicks. Be concise, cite exact file names and line numbers, and suggest concrete fixes. If the diff looks clean, state that briefly.

```diff
{diff}
```"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

# 3. Post the review as a PR comment
url = f"https://api.github.com/repos/{os.environ['REPO']}/issues/{os.environ['PR_NUMBER']}/comments"
headers = {
    "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    "Accept": "application/vnd.github+json",
}
requests.post(url, headers=headers, json={"body": f"### 🤖 Gemini PR Review\n\n{response.text}"}).raise_for_status()