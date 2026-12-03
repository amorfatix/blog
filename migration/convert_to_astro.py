import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(r"C:\Users\DELL\strangeloop-blog")
EXPORT_PATH = ROOT / "migration" / "typecho_export.json"
POSTS_DIR = ROOT / "src" / "content" / "posts"
PAGES_DIR = ROOT / "src" / "content" / "pages"
DATA_DIR = ROOT / "src" / "data"
PUBLIC_DIR = ROOT / "public"

TZ_CN = timezone(timedelta(hours=8))


def to_iso(ts: int) -> str:
    return datetime.fromtimestamp(ts, tz=TZ_CN).isoformat()


def to_date_str(ts: int) -> str:
    return datetime.fromtimestamp(ts, tz=TZ_CN).strftime("%Y-%m-%d %H:%M")


def clean_markdown(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("<!--markdown-->"):
        text = text[len("<!--markdown-->") :]
    return text.strip() + "\n"


def make_excerpt(md: str, max_len: int = 130) -> str:
    # Strip code blocks, images, links, headings, HTML tags for a clean plain summary
    s = re.sub(r"```[\s\S]*?```", " ", md)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", s)
    s = re.sub(r"^\s*\[[^\]]+\]:\s*\S+.*$", " ", s, flags=re.MULTILINE)
    s = re.sub(r"[#>*`~_]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= max_len:
        return s
    return s[: max_len - 1].rstrip() + "…"


def yaml_escape(val: str) -> str:
    return json.dumps(val, ensure_ascii=False)


def sanitize_url(url: str | None) -> str | None:
    if not url:
        return None
    u = url.strip()
    if u.startswith(("http://", "https://")):
        return u
    return None


def main() -> None:
    data = json.loads(EXPORT_PATH.read_text(encoding="utf-8"))
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    redirects_cf: list[str] = [
        "# Preserve Typecho legacy URLs with 301 redirects",
    ]
    redirects_vercel: list[dict] = []

    for item in data["contents"]:
        cid = item["cid"]
        title = item["title"].strip()
        raw_slug = str(item["slug"]).strip()
        body = clean_markdown(item["text"])
        created_iso = to_iso(item["created"])
        modified_iso = to_iso(item["modified"])
        excerpt = make_excerpt(body)

        categories = [m["name"] for m in item["metas"] if m["type"] == "category"]
        tags = [m["name"] for m in item["metas"] if m["type"] == "tag"]

        if item["type"] == "post":
            # Keep clean human-readable filenames; preserve slug for URL compatibility
            slug = raw_slug
            primary_category = categories[0] if categories else "未分类"
            frontmatter = [
                "---",
                f"title: {yaml_escape(title)}",
                f"cid: {cid}",
                f"slug: {yaml_escape(slug)}",
                f"pubDate: {created_iso}",
                f"updatedDate: {modified_iso}",
                f"category: {yaml_escape(primary_category)}",
                f"categories: {json.dumps(categories, ensure_ascii=False)}",
                f"tags: {json.dumps(tags, ensure_ascii=False)}",
                f"description: {yaml_escape(excerpt)}",
                f"draft: {'false' if item['status'] == 'publish' else 'true'}",
                "---",
                "",
            ]
            filename = f"{cid:02d}-{slug}.md"
            (POSTS_DIR / filename).write_text(
                "\n".join(frontmatter) + body, encoding="utf-8"
            )

            target = f"/posts/{slug}/"
            for legacy in (
                f"/index.php/archives/{cid}/",
                f"/index.php/archives/{cid}",
                f"/archives/{cid}/",
                f"/archives/{cid}",
            ):
                redirects_cf.append(f"{legacy} {target} 301")
                redirects_vercel.append(
                    {"source": legacy, "destination": target, "permanent": True}
                )
            if slug != str(cid):
                for legacy in (
                    f"/index.php/archives/{slug}/",
                    f"/index.php/archives/{slug}",
                ):
                    redirects_cf.append(f"{legacy} {target} 301")
                    redirects_vercel.append(
                        {"source": legacy, "destination": target, "permanent": True}
                    )

        elif item["type"] == "page":
            page_slug = "about" if raw_slug == "start-page" else raw_slug
            is_hidden = item["status"] != "publish"
            frontmatter = [
                "---",
                f"title: {yaml_escape(title)}",
                f"cid: {cid}",
                f"slug: {yaml_escape(page_slug)}",
                f"pubDate: {created_iso}",
                f"updatedDate: {modified_iso}",
                f"description: {yaml_escape(excerpt)}",
                f"hidden: {'true' if is_hidden else 'false'}",
                "---",
                "",
            ]
            (PAGES_DIR / f"{page_slug}.md").write_text(
                "\n".join(frontmatter) + body, encoding="utf-8"
            )
            target = f"/{page_slug}/"
            for legacy in (
                f"/index.php/{raw_slug}.html",
                f"/{raw_slug}.html",
            ):
                redirects_cf.append(f"{legacy} {target} 301")
                redirects_vercel.append(
                    {"source": legacy, "destination": target, "permanent": True}
                )

    # Group comments by cid and build parent/child tree (strip emails for privacy)
    by_cid: dict[str, dict[int, dict]] = {}
    for cm in data["comments"]:
        cid_key = str(cm["cid"])
        by_cid.setdefault(cid_key, {})[cm["coid"]] = {
            "coid": cm["coid"],
            "author": cm["author"],
            "url": sanitize_url(cm["url"]),
            "created": cm["created"],
            "date": to_date_str(cm["created"]),
            "text": cm["text"].strip(),
            "type": cm["type"],
            "parent": cm["parent"],
            "isAuthor": cm["author"] in {"amor", "hh"},
            "replies": [],
        }

    grouped_comments: dict[str, list[dict]] = {}
    for cid_key, nodes in by_cid.items():
        roots: list[dict] = []
        for coid, node in nodes.items():
            parent_id = node["parent"]
            if parent_id and parent_id in nodes:
                nodes[parent_id]["replies"].append(node)
            else:
                roots.append(node)
        grouped_comments[cid_key] = roots

    (DATA_DIR / "comments.json").write_text(
        json.dumps(grouped_comments, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (PUBLIC_DIR / "_redirects").write_text(
        "\n".join(redirects_cf) + "\n", encoding="utf-8"
    )
    (ROOT / "vercel.json").write_text(
        json.dumps({"redirects": redirects_vercel}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Converted posts={len(list(POSTS_DIR.glob('*.md')))}, "
        f"pages={len(list(PAGES_DIR.glob('*.md')))}, "
        f"commented_cids={len(grouped_comments)}"
    )


if __name__ == "__main__":
    main()
