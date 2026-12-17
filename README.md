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

To change the content, edit `site/index.html`. To change the look, edit the tokens at the top
of `site/styles.css`. To look at it: `cd site && python3 -m http.server 8000`.

The old address of the privacy page, `/#/privacy`, redirects to `/privacy/`.

Until December 2026 this was a Flutter web app (in git history before the commit "Remove the
Flutter app"). It was rebuilt as HTML because a canvas-rendered page had no headings, links or
text a search engine or screen reader could read, and needed a 2 MB script before anything
appeared.
