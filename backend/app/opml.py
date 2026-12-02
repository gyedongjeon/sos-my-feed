"""The subscriptions as OPML, the file feed readers use to move them from one to another."""

import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

from .db import get_connection
from .problem import Problem

# Far more than any list of subscriptions takes.
MAX_SIZE = 5 * 1024 * 1024


def export() -> bytes:
    root = ET.Element("opml", version="2.0")
    ET.SubElement(ET.SubElement(root, "head"), "title").text = "SOS My Feed"
    body = ET.SubElement(root, "body")
    with get_connection() as conn:
        for feed in conn.execute("SELECT url, title FROM feeds ORDER BY id"):
            ET.SubElement(body, "outline", text=feed["title"], title=feed["title"], type="rss", xmlUrl=feed["url"])
    ET.indent(root)
    return ET.tostring(root, encoding="UTF-8", xml_declaration=True)


def read(data: bytes) -> list[dict]:
    """Lists the feeds an OPML file holds, in its order and folders included, without
    subscribing to them: the page subscribes to them as it does to those of the catalog."""
    if len(data) > MAX_SIZE:
        raise Problem(413, "This file is too large.")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise Problem(422, "Not an OPML file.") from e
    if root.tag != "opml":
        raise Problem(422, "Not an OPML file.")
    listed: dict[str, dict] = {}
    for outline in root.iter("outline"):
        url = (outline.get("xmlUrl") or "").strip()
        if urlsplit(url).scheme not in ("https", "http") or url in listed:
            continue
        title = (outline.get("text") or outline.get("title") or "").strip() or urlsplit(url).hostname or url
        listed[url] = {"title": title[:500], "url": url}
    return list(listed.values())
