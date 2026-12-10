# AmirHossein Alishahi — Portfolio & Focus Workspace

Dependency-free public portfolio, printable HTML CV and private single-user browser vault. No backend or account provider. All private records stay local, encrypted at rest; the site code itself is public.

## Run locally

Node 22+ and Python 3.12+ recommended. `npm run serve`, then open http://localhost:8000. Do not double-click HTML; JS modules and Web Crypto need a trustworthy origin (HTTPS or localhost). `npm run check && npm test` runs syntax and core tests. For browser tests: `pip install playwright==1.57.0`, `python -m playwright install --with-deps chromium`, `python tests/browser_test.py`.

## Publish on GitHub Pages

Push repository files (NOT private import or backup files). On GitHub choose Settings → Pages → Build and deployment → Source: GitHub Actions. Run **Deploy portfolio** in Actions. The deployment uploads only `site/`; tests must pass before deployment. No tokens or secrets required. Public GitHub repository on free plan. If workflow permission or Pages settings need changes, make them in the GitHub UI. Do not publish personal records.

## Private workspace

Open Admin and enter the administrator access code supplied privately by the owner. The same code encrypts local data. If a legacy vault uses another passphrase, export its data with the previous version if needed, or choose Reset local data after entering the correct administrator code and explicitly confirming deletion. Reset affects this browser only. Add/edit applications and add, edit, move or remove sessions; track planned vs actual activity; select a Saturday-start week and normal/busy/crisis mode. Friday is protected. Mode changes preserve sessions with recorded progress and custom or manually edited tasks, but regenerate unfinished template sessions. A completed session initially sets actual minutes to planned if actual was zero; manually correct the actual field. Unchecking completion keeps recorded actual time. New weeks start in Normal mode. Reserve capacity is not a task. Normal: 32h10 planned + 4h reserve; busy: 32h30 + 2h reserve; crisis: 32h45. Insights are based on actual time. No reminders are sent externally.

Under Settings, import your separate private seed JSON once, ideally before recording progress. Import **replaces** all current records after confirmation. Export encrypted backups regularly. To move browsers, sign in and create a vault on the new device and import the encrypted backup using the old passphrase. Browser storage may be cleared or unavailable; there is no recovery for lost passphrases. Use a single active tab; concurrent writes from multiple tabs are not supported. Never share unencrypted seed files. No data sync or server-side admin authorization. The normal UI rejects incorrect administrator codes even on a fresh browser. The public repository contains only a salted PBKDF2-SHA256 verifier (600,000 iterations) for a randomly generated high-entropy access code, never the plaintext code. This is a client-side gate, not server-enforced authentication: a visitor can modify a local copy of the public app or bypass the interface, but cannot decrypt the owner's private records without the encryption passphrase. Do not treat this as access control for server resources. Encryption protects stored records, not an unlocked device, malicious browser extension, compromised site update, or weak passphrase. This is not a formal security audit. Host only trusted code and review changes before deployment.

## Content review

Public CV is a draft based on supplied background; confirm degree naming, rank, work details and any publication status before sharing. Confidential project names, private repository links and application history are intentionally omitted from the public site. Public portfolio is editable in `site/index.html` and `site/resume.html`.

Login hardening: after three incorrect codes, local sign-in and reset are disabled for 30 seconds; each subsequent failure doubles cooldown to at most 15 minutes. Attempt counters persist in localStorage across refreshes and tabs; a correct code clears them. The 10-minute idle lock is also checked after returning to a background tab. These are client-side deterrents, not a server-enforced rate limit: clearing browser storage, changing the client or attacking the verifier offline bypasses the cooldown. The high-entropy code and encrypted vault are the confidentiality protection. Never reuse this code elsewhere.
