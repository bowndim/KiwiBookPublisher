# wp_upload.py  –  upload book assets and create the WordPress page
#
# Flow:
#   1. Upload landscape PDF  -> media library  -> PDF URL
#   2. Upload cover JPG      -> media library  -> JPG URL
#   3. Create book page      -> [dflip source="PDF_URL" cover="JPG_URL"][/dflip]
#
# Returns the new page URL.

import re
import requests
from pathlib import Path

try:
    from config_local import WP_URL, WP_USER, WP_APP_PASSWORD, WP_BOOKS_PARENT
except ImportError:
    from config import WP_URL, WP_USER, WP_APP_PASSWORD, WP_BOOKS_PARENT


def _auth() -> tuple[str, str]:
    return (WP_USER, WP_APP_PASSWORD.replace(" ", ""))


def _api(path: str) -> str:
    return f"{WP_URL.rstrip('/')}/wp-json/wp/v2/{path}"


def upload_media(file_path: Path) -> dict:
    """Upload a file to the WordPress media library. Returns the media object."""
    file_path = Path(file_path)
    mime = "application/pdf" if file_path.suffix.lower() == ".pdf" else "image/jpeg"

    with open(file_path, "rb") as f:
        resp = requests.post(
            _api("media"),
            auth=_auth(),
            headers={
                "Content-Disposition": f'attachment; filename="{file_path.name}"',
                "Content-Type": mime,
            },
            data=f.read(),
        )

    resp.raise_for_status()
    media = resp.json()
    print(f"  uploaded {file_path.name} -> {media['source_url']}")
    return media


def title_to_slug(title: str) -> str:
    """Convert 'Hello Little Black Crow' -> 'hello-little-black-crow'."""
    slug = title.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    return slug


def create_book_page(title: str, pdf_url: str, jpg_url: str, jpg_media_id: int) -> dict:
    """Create a WordPress page for the book. Returns the page object."""
    slug = title_to_slug(title)

    # Proper Gutenberg shortcode block (matches existing book pages)
    shortcode = f'[dflip source="{pdf_url}" cover="{jpg_url}"][/dflip]'
    content = f"<!-- wp:shortcode -->\n{shortcode}\n<!-- /wp:shortcode -->"

    resp = requests.post(
        _api("pages"),
        auth=_auth(),
        json={
            "title":   title,
            "slug":    slug,
            "content": content,
            "status":          "draft",   # change to "publish" when ready to go live
            "parent":          WP_BOOKS_PARENT,
            "featured_media":  jpg_media_id,
            "meta": {
                "_kad_post_title":       "hide",
                "_kad_post_transparent": "disable",
            },
        },
    )

    resp.raise_for_status()
    page = resp.json()
    print(f"  page created (draft): {page['link']}")
    return page


def publish_book(landscape_pdf: Path, cover_jpg: Path, title: str) -> str:
    """Upload assets and create the book page. Returns the page URL."""
    print(f"Uploading {title} to WordPress ...")

    pdf_media  = upload_media(landscape_pdf)
    jpg_media  = upload_media(cover_jpg)
    page       = create_book_page(title, pdf_media["source_url"], jpg_media["source_url"], jpg_media["id"])

    return page["link"]


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4:
        print("Usage: python wp_upload.py <landscape.pdf> <cover.jpg> <Title>")
        sys.exit(1)
    url = publish_book(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    print(f"\nDone. Draft page: {url}")
