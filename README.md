# VulnLab

A small, **deliberately vulnerable** web application for learning web security.
Built with Python + Flask by **Getachew**.

> ## WARNING
> This app contains intentional security holes.
> - Run it **only on your own computer** (it binds to `127.0.0.1`).
> - **Never** deploy it to a public server, a school/work network, or the internet.
> - Practice **only** on systems you own or have written permission to test.
> - All data in it is fake.

## Vulnerabilities to practice

| Page | Weakness | Where the fix is |
|---|---|---|
| Login | SQL injection, verbose error messages | `# FIX:` comment in `app.py` |
| Search | Reflected XSS | `# FIX:` comment in `app.py` |
| Guestbook | Stored XSS | `# FIX:` comment in `app.py` |
| Profile (`?id=`) | IDOR / broken access control | `# FIX:` comment in `app.py` |
| Upload | Unrestricted file upload | `# FIX:` comment in `app.py` |
| Files (`?file=`) | Path traversal | `# FIX:` comment in `app.py` |
| Whole app | Weak secret key, weak passwords | `# VULN:` comment in `app.py` |

Suggested workflow: **find it, exploit it in your lab, then apply the FIX and confirm the attack no longer works.**

## Run it

Requires Python 3.

```
pip install flask
python app.py
```

Open http://127.0.0.1:5000

On Windows you can also double-click `START.bat`.

Test account: `getachew` / `pass1234`

## Ideas for next steps
- Intercept requests with Burp Suite or OWASP ZAP.
- Scan the app with Nmap and OWASP ZAP (your own lab only).
- Rewrite each vulnerable route securely and add tests.

## License
MIT. For educational use only. The author is not responsible for misuse.
