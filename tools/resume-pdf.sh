#!/bin/bash
# Makes site/Jeremiah-Parrack-Resume.pdf from site/resume/index.html (the print styles in
# site/styles.css are the PDF's layout) and records what it was made from, so check.py can
# tell when the PDF is stale. Run after any change to the résumé page or the stylesheet:
#   tools/resume-pdf.sh
# Needs Google Chrome. Prints the page count: it must stay 2.
set -euo pipefail
cd "$(dirname "$0")/.."
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[ -x "$chrome" ] || { echo "Google Chrome not found at $chrome (set CHROME)"; exit 1; }
port=8793
work="$(mktemp -d)"
(cd site && exec python3 -m http.server "$port" >/dev/null 2>&1) &
server=$!
trap 'kill "$server" 2>/dev/null; rm -rf "$work"' EXIT
sleep 1
"$chrome" --headless=new --disable-gpu --user-data-dir="$work" --no-pdf-header-footer \
  --print-to-pdf=site/Jeremiah-Parrack-Resume.pdf "http://localhost:$port/resume/" 2>/dev/null
pages=$(python3 -c "import re;print(len(re.findall(rb'/Type\s*/Page[^s]',open('site/Jeremiah-Parrack-Resume.pdf','rb').read())))")
cat site/resume/index.html site/styles.css | shasum -a 256 | cut -d' ' -f1 > resume-pdf.sha
echo "site/Jeremiah-Parrack-Resume.pdf: $pages pages"
[ "$pages" = 2 ] || { echo "the résumé must print on 2 pages"; exit 1; }
