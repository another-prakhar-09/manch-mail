# Manchtantra Welcome Mail — Sending Guide (`send_mail.py`)

Step-by-step instructions for sending **`welcome_mail_2026.html`** via **`send_mail.py`** with automatic inline `cid:` image attachments (works in Gmail, Outlook, and Apple Mail with zero extra `pip` packages).

---

## 1. Prerequisites

- **Python 3.8+** installed (`python --version`)
- All files kept in their default project layout:
  ```text
  manch_mail/
  ├── assets/email/              # 8 optimized inline email graphics
  ├── welcome_mail_2026.html     # Master HTML email template (edit this file)
  ├── welcome_mail_2026_cid.html # Auto-generated CID version (for external tools)
  ├── send_mail.py               # Zero-dependency Python SMTP mass-mailer
  └── recipients.txt             # (Create this) One recipient email per line
  ```

> [!IMPORTANT]
> Gmail and Google Workspace (`@iiitm.ac.in`) block standard account passwords over SMTP. You **must** use a 16-character **Google App Password** as `SMTP_PASS`.

---

## 2. Generate a Google App Password

1. Open your **Google Account → Security**.
2. Ensure **2-Step Verification** is turned **ON**.
3. Search for **App passwords** (or scroll under *2-Step Verification*).
4. Create a new app password (e.g., `Manchtantra Mailer`) and copy the **16-character code**.

---

## 3. Set SMTP Credentials in Terminal

Open **PowerShell** inside `D:\CODE\manch_mail` and set your sender credentials for the current session:

```powershell
$env:SMTP_USER = "manchtantra@iiitm.ac.in"   # Your club or sender email address
$env:SMTP_PASS = "abcd efgh ijkl mnop"       # Your 16-character Google App Password
```

*(If using **Command Prompt (`cmd.exe`)** instead of PowerShell)*:
```cmd
set SMTP_USER=manchtantra@iiitm.ac.in
set SMTP_PASS=abcd efgh ijkl mnop
```

---

## 4. Send a Test Email First

Always send a test copy to your own inbox before mailing the full batch:

```powershell
python send_mail.py --to your_email@iiitm.ac.in
```

You can also pass multiple addresses directly:

```powershell
python send_mail.py --to coordinator1@iiitm.ac.in coordinator2@iiitm.ac.in
```

---

## 5. Mass-Send to All 31 Inductees

1. Create **`recipients.txt`** in `D:\CODE\manch_mail` with **one email address per line** (blank lines and `#` comments are automatically ignored):
   ```text
   # Manchtantra Batch of 2026 Inductees
   student1@iiitm.ac.in
   student2@iiitm.ac.in
   student3@iiitm.ac.in
   ```

2. Run the mass-mailer:
   ```powershell
   python send_mail.py --recipients recipients.txt
   ```

> [!NOTE]
> `send_mail.py` sends an **individual email** to each recipient over a single authenticated TLS connection (`[1/31] Sent to ...`), so recipients do not see everyone else's addresses in the `To:` header.

---

## 6. CLI Options Reference

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--to EMAIL [EMAIL ...]` | *None* | Send to one or more space-separated email addresses |
| `--recipients FILE` | *None* | Path to a text file with one recipient email per line |
| `--subject "TEXT"` | `"Curtains Up, Batch of 2026! Welcome to Manchtantra \| ABV-IIITM Gwalior"` | Override the email subject line |
| `--smtp-host HOST` | `smtp.gmail.com` *(or `$env:SMTP_HOST`)* | Custom SMTP server hostname |
| `--smtp-port PORT` | `465` *(or `$env:SMTP_PORT`)* | Custom SMTP SSL port |
| `--export-cid` | `False` | Regenerate `welcome_mail_2026_cid.html` without sending emails |

### Examples

**Custom Subject Line:**
```powershell
python send_mail.py --recipients recipients.txt --subject "Welcome to Manchtantra — Cast of 2026!"
```

**Refresh `welcome_mail_2026_cid.html` after editing `welcome_mail_2026.html`:**
```powershell
python send_mail.py --export-cid
```

---

## 7. Before-You-Send Checklist

- [ ] Update social links (`INSTAGRAM`, `YOUTUBE`, `EMAIL US`) at the bottom of `welcome_mail_2026.html`.
- [ ] Preview `welcome_mail_2026.html` in a browser to confirm layout and names.
- [ ] Send a `--to` test email to yourself and check both desktop and mobile Gmail.
- [ ] Run `--recipients recipients.txt` to deliver to all 31 inductees.
