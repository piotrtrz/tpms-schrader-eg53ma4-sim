"""Embed the tested offline page, enabling only the on-device API adapter."""
from pathlib import Path

Import("env")
html = Path(env["PROJECT_DIR"], "web/index.html").read_text(encoding="utf-8")
flag = "const device = false;"
assert html.count(flag) == 1 and ')HTML"' not in html
target = Path(env.subst("$BUILD_DIR"), "generated")
target.mkdir(parents=True, exist_ok=True)
header = target / "page.h"
data = 'static const char page[] PROGMEM = R"HTML(' + html.replace(flag, "const device = true;") + ')HTML";\n'
if not header.exists() or header.read_text(encoding="utf-8") != data:
    header.write_text(data, encoding="utf-8")
env.Append(CPPPATH=[str(target)])
