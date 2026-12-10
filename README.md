# AmirHossein Alishahi — public academic CV

A static, English-language academic CV and selected-project portfolio. Only public professional and research information is published. No JavaScript, login, planner, storage, analytics, application tracking or backend.

## Local preview
Run `python3 -m http.server 8000 --directory site`, then open http://localhost:8000.

## Tests and publication
Run `python tests/static_test.py`. Optional browser checks: `pip install playwright==1.57.0`, `python -m playwright install --with-deps chromium`, then `python tests/browser_test.py`. GitHub Actions validates before deploying the allowlisted site directory to Pages. Set Settings → Pages → Source to GitHub Actions.

For a separate username.github.io repository, copy only the files in the current revision (not the previous repository's history). The public CV and printable CV use the same local stylesheet. Keep any application tracking and personal information outside this repository.
