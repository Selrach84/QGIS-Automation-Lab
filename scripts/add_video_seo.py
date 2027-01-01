#!/usr/bin/env python3
"""Add a new YouTube video to the site's SEO surfaces (idempotent).

Usage: python3 add_video_seo.py <video_id> "<title>" ["<short url or shorts/videos>"]
  - appends a ListItem to the index.html JSON-LD ItemList
  - adds a VideoObject for the video to the same @graph
  - adds a "Watch the Short" link in the hero sub-line if missing
  - records the video in seo/video-metadata.json
Run from the repo root or anywhere (paths are resolved from this file).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://selrach84.github.io/QGIS-Automation-Lab/"
LD_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def main():
    vid, title = sys.argv[1], sys.argv[2]
    is_short = (sys.argv[3] if len(sys.argv) > 3 else "shorts") == "shorts"
    url = f"https://www.youtube.com/shorts/{vid}" if is_short else f"https://youtu.be/{vid}"

    html_path = ROOT / "index.html"
    html = html_path.read_text()

    m = LD_RE.search(html)
    data = json.loads(m.group(2))
    graph = data["@graph"]

    # 1. ItemList entry
    item_list = next(n for n in graph if n.get("@type") == "ItemList")
    if not any(i.get("url", "").find(vid) >= 0 for i in item_list["itemListElement"]):
        item_list["itemListElement"].append({
            "@type": "ListItem",
            "position": len(item_list["itemListElement"]) + 1,
            "url": url,
            "name": title,
        })

    # 2. VideoObject (dedupe on contentUrl — that is the field we write)
    if not any(n.get("@type") == "VideoObject" and vid in (n.get("contentUrl") or "") for n in graph):
        graph.append({
            "@type": "VideoObject",
            "name": title,
            "description": (
                "Five GIS jobs one command: create and edit vector data and attributes, "
                "extract features from imagery, check quality against acceptance criteria, "
                "write metadata, and convert between GIS formats."
            ),
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"],
            "uploadDate": "2027-01-01T05:37:00+08:00",
            "contentUrl": url,
            "embedUrl": f"https://www.youtube.com/embed/{vid}",
            "publisher": {"@id": SITE + "#org"},
            "isPartOf": {"@id": SITE + "#org"},
        })

    html = html[:m.start(2)] + json.dumps(data) + html[m.end(2):]

    # 3. hero link
    if url not in html:
        anchor = '<a href="https://www.youtube.com/shorts/1IeUC-S3MQM">Watch the Short ↗</a>'
        html = html.replace(
            anchor,
            f'{anchor} &nbsp;·&nbsp; <a href="{url}">Watch the 5-capability Short ↗</a>',
            1,
        )
    html_path.write_text(html)

    # 4. seo/video-metadata.json
    vm_path = ROOT / "seo/video-metadata.json"
    vm = json.loads(vm_path.read_text())
    vm[vid] = {"title": title, "url": url}
    vm_path.write_text(json.dumps(vm, indent=2) + "\n")

    print(f"added {vid} -> {url} (items={len(item_list['itemListElement'])})")


if __name__ == "__main__":
    main()
