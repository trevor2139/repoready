# RepoReady
Copy the folder. Install Python 3.9+ if needed. No dependencies.
Run `python3 repoready.py sample` for demo.txt, `python3 repoready.py /path/to/repo` for your own tree and `python3 -m unittest` for tests.
Exit 0 means all signals present, 1 gaps, 2 input error.

[OpenSSF Scorecard](https://github.com/ossf/scorecard) focuses on security health.
RepoReady gives offline evidence paths and actionable release checklist items
even before the first commit. Reads local files without running project scripts.
Filename and keyword heuristics can miss custom layouts or mistake placeholders
for evidence. Supports common Python, JS, Go and browser test names, GitHub,
GitLab, CircleCI and Jenkins, VERSION, package.json and simple pyproject versions.
Verify licenses, actual CI runs and successful builds separately.
