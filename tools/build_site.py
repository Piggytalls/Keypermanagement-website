#!/usr/bin/env python3
"""
Render the Keyper landing page from content/site_content.yaml + templates/.

This is the ONLY thing that should ever write index.html, robots.txt or
sitemap.xml. To change site text, contact details, services, plans, FAQ,
etc. — edit content/site_content.yaml and rerun this script. Do not
hand-edit the generated files; they carry a header saying so, but the
build will silently clobber any manual edits next time it runs.

Usage:
    python3 tools/build_site.py
    python3 tools/build_site.py --content content/site_content.yaml --out .
"""

import argparse
import datetime
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

sys.path.insert(0, str(Path(__file__).parent))
from icons import render_icon  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load_content(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def icon_global(name, stroke_width=None, viewbox=None, cls=None):
    return Markup(render_icon(name, stroke_width=stroke_width, viewbox=viewbox, cls=cls))


def build(content_path: Path, templates_dir: Path, out_dir: Path,
          landing_path: Path, blog_path: Path, de_path: Path) -> None:
    content = load_content(content_path)

    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals["icon"] = icon_global
    env.globals["current_year"] = datetime.date.today().year
    env.globals["build_date"] = datetime.date.today().isoformat()

    # SEO landing pages live in their own content file — one entry per page,
    # each rendered through templates/landing.html.j2. Exposed to every
    # template as `landing_pages` (for nav/footer/sitemap links) and
    # `pages_by_slug` (so a page can look up its `related` siblings).
    landing = load_content(landing_path) if landing_path.exists() else {"pages": []}
    landing_pages = landing.get("pages") or []
    content["landing_pages"] = landing_pages
    content["pages_by_slug"] = {p["slug"]: p for p in landing_pages}

    # Owner Guides (blog) live in content/blog_posts.yaml — each post renders
    # through templates/blog_post.html.j2, the list through blog_index.html.j2
    # to guides.html. Exposed as `posts` and `posts_by_slug`.
    blog = load_content(blog_path) if blog_path.exists() else {"posts": []}
    posts = blog.get("posts") or []
    content["posts"] = posts
    content["posts_by_slug"] = {p["slug"]: p for p in posts}

    # German pages (Deutsch) live in content/pages_de.yaml and render through
    # landing.html.j2 with lang="de". `de_alternates` maps each English page
    # ("index" for the homepage) to its German twin so both sides can emit
    # hreflang links. German slugs join pages_by_slug so `related` resolves.
    de = load_content(de_path) if de_path.exists() else {"pages": []}
    de_pages = de.get("pages") or []
    content["de_pages"] = de_pages
    content["de_ui"] = de.get("ui") or {}
    content["pages_by_slug"].update({p["slug"]: p for p in de_pages})
    content["de_alternates"] = {(p.get("en_slug") or "index"): p["slug"] for p in de_pages}

    targets = {
        "index.html.j2": out_dir / "index.html",
        "services.html.j2": out_dir / "services.html",
        "plans.html.j2": out_dir / "plans.html",
        "areas.html.j2": out_dir / "areas.html",
        "about.html.j2": out_dir / "about.html",
        "contact.html.j2": out_dir / "contact.html",
        "blog_index.html.j2": out_dir / "guides.html",
        "privacy.html.j2": out_dir / "privacy.html",
        "terms.html.j2": out_dir / "terms.html",
        "robots.txt.j2": out_dir / "robots.txt",
        "llms.txt.j2": out_dir / "llms.txt",
        "sitemap.xml.j2": out_dir / "sitemap.xml",
    }

    for template_name, out_path in targets.items():
        template = env.get_template(template_name)
        rendered = template.render(**content)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"  wrote {out_path.relative_to(ROOT)}")

    landing_template = env.get_template("landing.html.j2")
    for page in landing_pages:
        out_path = out_dir / f"{page['slug']}.html"
        rendered = landing_template.render(page=page, **content)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"  wrote {out_path.relative_to(ROOT)}")

    for page in de_pages:
        out_path = out_dir / f"{page['slug']}.html"
        rendered = landing_template.render(page=page, ui=content["de_ui"], **content)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"  wrote {out_path.relative_to(ROOT)}")

    post_template = env.get_template("blog_post.html.j2")
    for post in posts:
        out_path = out_dir / f"{post['slug']}.html"
        rendered = post_template.render(post=post, **content)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"  wrote {out_path.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--content",
        default=str(ROOT / "content" / "site_content.yaml"),
        help="Path to the YAML content file",
    )
    parser.add_argument(
        "--templates",
        default=str(ROOT / "templates"),
        help="Path to the templates directory",
    )
    parser.add_argument(
        "--out",
        default=str(ROOT),
        help="Directory to write generated files into",
    )
    parser.add_argument(
        "--landing",
        default=str(ROOT / "content" / "landing_pages.yaml"),
        help="Path to the SEO landing-page content file",
    )
    parser.add_argument(
        "--blog",
        default=str(ROOT / "content" / "blog_posts.yaml"),
        help="Path to the Owner Guides (blog) content file",
    )
    parser.add_argument(
        "--de",
        default=str(ROOT / "content" / "pages_de.yaml"),
        help="Path to the German pages content file",
    )
    args = parser.parse_args()

    print("Building Keyper site...")
    build(Path(args.content), Path(args.templates), Path(args.out),
          Path(args.landing), Path(args.blog), Path(args.de))
    print("Done.")


if __name__ == "__main__":
    main()
