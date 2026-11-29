import re
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

REPO = "https://github.com/monapdx/The-Misogyny-Podcast"
FEED = "https://raw.githubusercontent.com/monapdx/The-Misogyny-Podcast/main/feed.xml"
ATOM = "http://www.w3.org/2005/Atom"
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*\[(.+?)\]\(\.?/?(episodes/episode-\d+\.md)\)\s*\|", re.M)

readme = Path("README.md").read_text(encoding="utf-8")
_, table = readme.split("<!-- EPISODES_TABLE_START -->", 1)
table, _ = table.split("<!-- EPISODES_TABLE_END -->", 1)
episodes = sorted(ROW.findall(table), key=lambda row: int(row[0]), reverse=True)
if not episodes:
    raise SystemExit("The README episode table has no matching rows.")

ET.register_namespace("atom", ATOM)
rss = ET.Element("rss", version="2.0")
channel = ET.SubElement(rss, "channel")
ET.SubElement(channel, "title").text = "The Misogyny Podcast"
ET.SubElement(channel, "link").text = REPO
ET.SubElement(channel, "description").text = (
    "Episode transcripts from The Misogyny Podcast, a fictional satire for mature audiences."
)
ET.SubElement(channel, "language").text = "en"
ET.SubElement(channel, f"{{{ATOM}}}link", href=FEED, rel="self", type="application/rss+xml")

for number, title, path in episodes:
    if not Path(path).is_file():
        raise SystemExit(f"Episode {number} links to a missing transcript: {path}")
    url = urljoin(f"{REPO}/blob/main/", path)
    item = ET.SubElement(channel, "item")
    ET.SubElement(item, "title").text = f"Episode {number}: {title}"
    ET.SubElement(item, "link").text = url
    ET.SubElement(item, "guid", isPermaLink="true").text = url

ET.indent(rss, space="  ")
Path("feed.xml").write_bytes(ET.tostring(rss, encoding="utf-8", xml_declaration=True) + b"\n")
