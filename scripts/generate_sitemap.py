#!/usr/bin/env python3
"""Generate sitemap.xml and robots.txt for public routes and content deep links."""
from __future__ import annotations

import json, re
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "replica" / "libtv-replica"
BASE = "https://changs0899-stack.github.io/libtv-creator-skills"

app = (WEB / "app.js").read_text(encoding="utf-8")
match = re.search(r"const activityIds = \[([0-9,]+)\]", app)
activity_ids = [int(value) for value in match.group(1).split(",")] if match else []
article_text = (WEB / "academy-articles.js").read_text(encoding="utf-8")
articles = json.loads(article_text[article_text.index("["):article_text.rindex("]") + 1])

routes = ["", "/activity", "/academy", "/plugin", "/desktop", "/mobile", "/feature-updates", "/3d-box"]
routes += [f"/activity/{activity_id}" for activity_id in activity_ids]
routes += [f"/academy/article/{article['articleId']}" for article in articles]
urls = [BASE + quote(route, safe="/") for route in routes]
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f"  <url><loc>{escape(url)}</loc></url>" for url in urls]
xml.append("</urlset>")
(WEB / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
(WEB / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
print(f"sitemap: {len(urls)} URLs ({len(activity_ids)} activities, {len(articles)} articles)")
