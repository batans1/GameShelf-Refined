import re
import urllib.request

html = urllib.request.urlopen("http://localhost:5068/").read().decode("utf-8", "replace")
# Home store cards: link then later a label
for m in re.finditer(
    r'href="(/Platforms/Deals/[^"]+)"[\s\S]{0,800}?(Steam|GOG|Epic Games|Playstation store)',
    html,
    flags=re.I,
):
    print(m.group(2), "->", m.group(1))
