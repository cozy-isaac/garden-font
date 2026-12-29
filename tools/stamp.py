"""Put a fingerprint of the font in the address the page loads it from, so browsers never show an old copy."""
import hashlib, os, re
docs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "")
mark = hashlib.sha256(open(docs + "Garden.woff2", "rb").read()).hexdigest()[:8]
page = open(docs + "index.html", encoding="utf-8").read()
new, n = re.subn(r"url\(Garden\.woff2(\?v=\w+)?\)", "url(Garden.woff2?v=%s)" % mark, page)
assert n == 1, "the page should load Garden.woff2 exactly once"
open(docs + "index.html", "w", encoding="utf-8").write(new); print("font fingerprint", mark)
