"""Embed the tested offline page, enabling only the on-device API adapter."""
from pathlib import Path

if "Import" not in globals():
    import sys
    root = Path(__file__).parent
    target = Path(sys.argv[1])
else:
    Import("env")
    root = Path(env["PROJECT_DIR"])
    target = Path(env.subst("$BUILD_DIR"), "generated")
    env.Append(CPPPATH=[str(target)])
html = (root / "web/index.html").read_text(encoding="utf-8")
flag = "const device = false;"
assert html.count(flag) == 1 and ')HTML"' not in html
target.mkdir(parents=True, exist_ok=True)
header = target / "page.h"
data = 'static const char page[] PROGMEM = R"HTML(' + html.replace(flag, "const device = true;") + ')HTML";\n'
if not header.exists() or header.read_text(encoding="utf-8") != data:
    header.write_text(data, encoding="utf-8")
