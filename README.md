<h1 align="center">🦉 Ouser</h1>

<p align="center"><b>OSINT Username Scanner</b><br/>
username · OSINT · profile presence · 70+ sites · confidence card · private export</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/Ouser/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — For OSINT research and authorised use only. Do **not** use Ouser for
> stalking, harassment or any unlawful tracking. You are solely responsible for
> how you use it.

## 📌 Overview

Ouser checks whether a username has a **public profile page** across 70+ sites —
social networks, video, blogging, dev/tech, creative, music, gaming and
commerce platforms. It does **not** guess: every hit is cross-checked. The same
site is also asked for a random name that nobody has. The hit is **confirmed** only
when the site refuses that name, or when only the real page names the user in its title.

The judge is deliberately strict. A `404` or a page without the name is **not**
a hit. `401`, `403`, `429` and `5xx` are reported as **blocked**, not as a
profile. A site that gives the same answer for both names is flagged
**unverified** — so the result you get is evidence, not noise.

Every scan ends with a **confidence card** that grades the quality of the
evidence (A–F) from how many sites actually answered, and reports can be
exported to **JSON, TXT and HTML** in a private, `0600`-permissioned folder under
`~/.local/share/ouser/reports`.

## 💭 Why I built this

Most username checkers call a name "found" the moment a page returns `200`, which
is how you end up with dozens of false hits on sites that answer `200` for every
possible name. I wanted the opposite: a scanner that treats a hit as a claim it
has to justify — a name that nobody has must get another answer — and that tells me honestly how much it could and couldn't verify.

## ✨ Features

- **70+ sites** — social, video, blog, dev, creative, music, gaming, commerce
- **Strict judge** — rejects 404s and blocks, and cross-checks every hit with an invented name
- **Confidence card** — A–F grade on the evidence quality of each scan
- **Single & batch** — one username, or up to 100 names from a file; an interrupted batch goes on later
- **Own sites** — use a JSON list of your own
- **Threaded** — concurrent checks (1–20) with a live progress bar
- **Private export** — JSON, TXT and HTML in a `0700`/`0600` report folder
- **Clean exits** — Ctrl-C stops a scan and still shows partial results
- Interactive menu and full CLI

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Optional / third-party Python packages:** `requests`

## 📥 Install

```bash
git clone https://github.com/owlsecx/Ouser.git
cd Ouser
pip install .           # installs the `Ouser` command
# or: python3 -m ouser
```

Needs [`requests`](https://pypi.org/project/requests/) for the HTTP checks
(`pip install .[http]`); everything else is the standard library.

## 🚀 Usage

```bash
Ouser                          # interactive menu
Ouser --scan owluser            # check one username and save a report
Ouser --card owluser            # check one username and print the card
Ouser --scan owluser --threads 15 -o ./reports
Ouser --batch names.txt         # one username per line
Ouser --batch names.txt --resume
Ouser --list-sites > sites.json # the list as a template
Ouser --scan owluser --sites sites.json
Ouser --version
```

## 🗂️ Project layout

A Python package (`ouser/`): `constants`, `colours`, `clock`, `ui`, `banner`,
`help_text`, `htmlkit`, `screen`, `username`, `paths`, `judge`, `confidence`, `sites`,
`deps`, `scan`, `summary`, `export`, `store`, `interactive`, `menu`, `signals`,
`cli` and `entry_point`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/Ouser/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
