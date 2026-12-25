# jparrack.com

Jeremiah Parrack's personal site. Plain HTML and CSS, no framework and no build step.

- `site/` is what is published: `index.html`, `privacy/index.html` (the privacy policy for
  FlowJitsu and the other apps; its address is on the app stores), `404.html`, `styles.css`,
  the fonts (IBM Plex Sans and Instrument Serif, SIL Open Font License, self-hosted), icons.
- `check.py` checks the site without a browser: one `h1` and headings in order, landmarks,
  `lang`, titles and descriptions, every link and anchor resolves, nothing loads from another
  host, the CSS takes every colour, size and duration from the token block at its top, and
  every text colour meets its contrast ratio. `python3 check.py`.
- `.github/workflows/main.yaml` runs the check on every push and publishes `site/` to GitHub
  Pages on a push to `master`.

- `site/resume/index.html` is the résumé, and the only copy that is kept up to date (the
  Google Docs are retired). `site/Jeremiah-Parrack-Resume.pdf` is that page printed:
  `tools/resume-pdf.sh` makes it (two pages; the print styles are its layout), and the check
  fails if the page or the stylesheet changed after the PDF was made.

**Keeping it current.** When an app is released, or something worth showing is done (at
work too), the home page and the résumé are updated in the same piece of work, without
asking: the rule and its limits are in the fleet's `machines-claude/manager.md`. A new app
gets its entry on the home page (a picture in `site/shots/`, 480 x 1043, when it joins the
featured three; otherwise a row under "More of my own"), its `MobileApplication` block in
the structured data, the count of apps in the sentence under the apps and in the résumé,
and a new "Last updated" date. Only what is public and true goes on: a store link that
answers, a number that was read that day.

**The app pictures are the store's pictures.** Whenever an app's screenshots are changed
in App Store Connect, the site changes too (owner, 25 Dec 2026): `tools/store-shots.py`
fetches the live store pictures and rewrites `site/shots/`; `tools/store-shots.py --check`
says which apps' store pictures have changed since (it reads Apple's public lookup, so only
after the new version is live). FlowJitsu's three pictures are raw screens kept by hand.

To change the content, edit `site/index.html`. To change the look, edit the tokens at the top
of `site/styles.css`. To look at it: `cd site && python3 -m http.server 8000`.

The old address of the privacy page, `/#/privacy`, redirects to `/privacy/`.

Until December 2026 this was a Flutter web app (in git history before the commit "Remove the
Flutter app"). It was rebuilt as HTML because a canvas-rendered page had no headings, links or
text a search engine or screen reader could read, and needed a 2 MB script before anything
appeared.
