# email_intake.py  –  fetch book PDFs from the dedicated Gmail inbox
#
# Connects via IMAP, finds unread emails from the Brother scanner,
# saves the PDF attachment to rotator/, runs the processing pipeline,
# then marks the email as read.
#
# Manual trigger:  python email_intake.py
# Future trigger:  GitHub Actions cron (see .github/workflows/intake.yml)

import imaplib
import email
import email.message
from email.header import decode_header
from pathlib import Path

try:
    from config_local import *          # real credentials (gitignored)
except ImportError:
    from config import *                # placeholder fallback


def _decode_str(value: str | bytes) -> str:
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    return value


def fetch_book_emails() -> list[Path]:
    """Connect to Gmail, download PDF attachments from Brother scanner emails.

    Returns list of Paths for each downloaded PDF.
    """
    saved: list[Path] = []
    ROTATOR_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Connecting to Gmail as {GMAIL_ADDRESS} …")
    with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
        imap.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD.replace(" ", ""))
        imap.select("INBOX")

        # Search for unread emails matching sender + subject
        status, data = imap.search(
            None,
            f'(UNSEEN FROM "{ALLOWED_SENDER}" SUBJECT "{EXPECTED_SUBJECT}")'
        )
        if status != "OK":
            print("IMAP search failed.")
            return saved

        msg_ids = data[0].split()
        print(f"Found {len(msg_ids)} unread book email(s).")

        for msg_id in msg_ids:
            status, msg_data = imap.fetch(msg_id, "(RFC822)")
            if status != "OK":
                continue

            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)

            pdf_path = _extract_pdf(msg)
            if pdf_path:
                saved.append(pdf_path)
                # Mark as read so we don't reprocess on next run
                imap.store(msg_id, "+FLAGS", "\\Seen")
                print(f"  marked email {msg_id.decode()} as read")
            else:
                print(f"  warning: no PDF attachment found in email {msg_id.decode()}, skipping")

    return saved


def _extract_pdf(msg: email.message.Message) -> Path | None:
    """Pull the first PDF attachment out of *msg* and save to ROTATOR_DIR."""
    for part in msg.walk():
        if part.get_content_maintype() == "multipart":
            continue
        if part.get("Content-Disposition") is None:
            continue

        filename_raw = part.get_filename()
        if not filename_raw:
            continue

        filename, enc = decode_header(filename_raw)[0]
        filename = _decode_str(filename) if enc is None else filename.decode(enc or "utf-8")

        if not filename.lower().endswith(".pdf"):
            continue

        dest = ROTATOR_DIR / Path(filename).name
        dest.write_bytes(part.get_payload(decode=True))
        print(f"  saved attachment -> {dest}")
        return dest

    return None


if __name__ == "__main__":
    from pipeline import process_book

    pdfs = fetch_book_emails()
    if not pdfs:
        print("No new books to process.")
    else:
        for pdf in pdfs:
            print(f"\nProcessing {pdf.name} …")
            try:
                process_book(pdf)
            except Exception as exc:
                print(f"  ERROR processing {pdf.name}: {exc}")
