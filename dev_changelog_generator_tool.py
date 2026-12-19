# Changelog Generator
# Turn Conventional Commits into a grouped Markdown changelog.
import re
from collections import defaultdict

COMMIT_RE = re.compile(
    r"^(?P<type>feat|fix|docs|style|refactor|perf|test|build|ci|chore)"
    r"(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s*(?P<subject>.+)$")

SECTIONS = [("feat", "Features"), ("fix", "Bug Fixes"),
            ("perf", "Performance"), ("refactor", "Refactoring"),
            ("docs", "Documentation"), ("test", "Tests"),
            ("build", "Build"), ("ci", "CI"),
            ("style", "Style"), ("chore", "Chores")]

def parse_commit(line, sha=""):
    match = COMMIT_RE.match(line.strip())
    if not match:
        return {"type": "other", "scope": None, "subject": line.strip(),
                "breaking": False, "sha": sha}
    data = match.groupdict()
    return {"type": data["type"], "scope": data["scope"],
            "subject": data["subject"].strip(),
            "breaking": bool(data["bang"]) or "BREAKING CHANGE" in line,
            "sha": sha}

def parse_log(lines):
    commits = []
    for line in lines:
        if not line.strip():
            continue
        parts = line.split(" ", 1)
        if len(parts) == 2 and re.fullmatch(r"[0-9a-f]{7,40}", parts[0]):
            commits.append(parse_commit(parts[1], sha=parts[0][:7]))
        else:
            commits.append(parse_commit(line))
    return commits

def suggest_bump(commits):
    if any(c["breaking"] for c in commits):
        return "major"
    if any(c["type"] == "feat" for c in commits):
        return "minor"
    if any(c["type"] in ("fix", "perf") for c in commits):
        return "patch"
    return "none"

def next_version(current, bump):
    major, minor, patch = (int(p) for p in current.split("."))
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    return current

def build_changelog(commits, version, date="2026-12-19"):
    grouped = defaultdict(list)
    for commit in commits:
        grouped[commit["type"]].append(commit)
    lines = [f"## [{version}] - {date}", ""]
    breaking = [c for c in commits if c["breaking"]]
    if breaking:
        lines += ["### Breaking Changes", ""]
        lines += [f"- {c['subject']}" for c in breaking] + [""]
    for type_name, title in SECTIONS:
        if type_name not in grouped:
            continue
        lines += [f"### {title}", ""]
        for c in grouped[type_name]:
            scope = f"**{c['scope']}:** " if c["scope"] else ""
            sha = f" ({c['sha']})" if c["sha"] else ""
            lines.append(f"- {scope}{c['subject']}{sha}")
        lines.append("")
    return "\n".join(lines).rstrip()

SAMPLE_LOG = [
    "a1b2c3d feat(site): add animated pricing cards",
    "e4f5a6b fix(cart): correct UPI total rounding",
    "c7d8e9f feat(bot): smarter in-site assistant replies",
    "0a1b2c3 docs: update README screenshots",
    "3d4e5f6 perf(images): lazy-load gallery photos",
    "6a7b8c9 refactor(api)!: rename order endpoint fields",
    "9d0e1f2 chore: bump dependencies",
]

def main():
    commits = parse_log(SAMPLE_LOG)
    bump = suggest_bump(commits)
    version = next_version("1.4.2", bump)
    print(build_changelog(commits, version))
    print(f"\nSuggested bump: {bump}  ->  next version {version}")
    print("Commits parsed:", len(commits))

if __name__ == "__main__":
    main()
