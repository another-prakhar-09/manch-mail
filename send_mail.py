"""
Manchtantra (ABV-IIITM Gwalior) — Batch of 2026 Welcome Mail Sender
-------------------------------------------------------------------
Automatically converts local `assets/email/*` image paths in `welcome_mail_2026.html`
into inline MIME `cid:` attachments so images render reliably in Gmail, Outlook, and Apple Mail.

Usage:
  1. Export CID-rewritten HTML (for Nodemailer / external tools):
       python send_mail.py --export-cid

  2. Send a test or mass email via Gmail / SMTP:
       set SMTP_USER=manchtantra@iiitm.ac.in
       set SMTP_PASS=your_16_char_app_password
       python send_mail.py --to student1@iiitm.ac.in student2@iiitm.ac.in
       # Or load recipients from a text/CSV file (one email per line):
       python send_mail.py --recipients recipients.txt
"""

import argparse
import mimetypes
import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "welcome_mail_2026.html"
CID_OUTPUT_PATH = BASE_DIR / "welcome_mail_2026_cid.html"

DEFAULT_SUBJECT = "Curtains Up, Batch of 2026! Welcome to Manchtantra | ABV-IIITM Gwalior"


def build_cid_html_and_manifest(html_text: str):
    """Rewrites `<img src="assets/..." data-cid="KEY">` to `src="cid:KEY"` and returns attachment map."""
    attachments = {}  # cid -> Path

    pattern = re.compile(
        r'(<img\b[^>]*?\bsrc=")([^"]+)("[^>]*?\bdata-cid=")([^"]+)(")',
        re.IGNORECASE,
    )

    def _replacer(match):
        prefix, rel_src, mid, cid_key, suffix = match.groups()
        img_path = (BASE_DIR / rel_src).resolve()
        if not img_path.exists():
            raise FileNotFoundError(f"Missing image asset referenced in HTML: {img_path}")
        attachments[cid_key] = img_path
        return f'{prefix}cid:{cid_key}{mid}{cid_key}{suffix}'

    cid_html = pattern.sub(_replacer, html_text)
    return cid_html, attachments


def create_email_message(sender: str, recipient: str, subject: str, cid_html: str, attachments: dict) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"Manchtantra — ABV-IIITM <{sender}>"
    msg["To"] = recipient

    msg.set_content(
        "Welcome to Manchtantra — The Official Dramatics Club of ABV-IIITM Gwalior!\n"
        "Please view this email in an HTML-capable mail client to see the Official Cast of 2026 Playbill."
    )
    msg.add_alternative(cid_html, subtype="html")
    html_part = msg.get_payload()[1]

    for cid_key, img_path in attachments.items():
        mime_type, _ = mimetypes.guess_type(str(img_path))
        maintype, subtype = (mime_type or "image/jpeg").split("/", 1)
        with open(img_path, "rb") as f:
            html_part.add_related(
                f.read(),
                maintype=maintype,
                subtype=subtype,
                cid=f"<{cid_key}>",
                filename=img_path.name,
            )

    return msg


def main():
    parser = argparse.ArgumentParser(description="Send Manchtantra Batch of 2026 HTML Welcome Email")
    parser.add_argument("--export-cid", action="store_true", help="Write welcome_mail_2026_cid.html for Nodemailer/SMTP tools")
    parser.add_argument("--to", nargs="*", default=[], help="One or more recipient email addresses")
    parser.add_argument("--recipients", type=str, help="Path to a file containing one recipient email per line")
    parser.add_argument("--subject", type=str, default=DEFAULT_SUBJECT, help="Email subject line")
    parser.add_argument("--smtp-host", type=str, default=os.environ.get("SMTP_HOST", "smtp.gmail.com"))
    parser.add_argument("--smtp-port", type=int, default=int(os.environ.get("SMTP_PORT", "465")))
    args = parser.parse_args()

    html_raw = TEMPLATE_PATH.read_text(encoding="utf-8")
    cid_html, attachments = build_cid_html_and_manifest(html_raw)

    if args.export_cid:
        CID_OUTPUT_PATH.write_text(cid_html, encoding="utf-8")
        print(f"Exported CID-ready HTML to: {CID_OUTPUT_PATH}")
        print(f"Verified {len(attachments)} inline CID attachments:")
        for k, p in attachments.items():
            print(f"  cid:{k:<14} -> {p.relative_to(BASE_DIR)} ({p.stat().st_size / 1024:.1f} KB)")
        if not args.to and not args.recipients:
            return

    recipients = list(args.to)
    if args.recipients:
        lines = Path(args.recipients).read_text(encoding="utf-8").splitlines()
        recipients.extend([ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")])

    if not recipients:
        parser.print_help()
        return

    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    if not smtp_user or not smtp_pass:
        raise RuntimeError("Set SMTP_USER and SMTP_PASS environment variables before sending.")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(args.smtp_host, args.smtp_port, context=context) as server:
        server.login(smtp_user, smtp_pass)
        for idx, rcpt in enumerate(recipients, start=1):
            msg = create_email_message(smtp_user, rcpt, args.subject, cid_html, attachments)
            server.send_message(msg)
            print(f"[{idx}/{len(recipients)}] Sent to {rcpt}")


if __name__ == "__main__":
    main()
