# REDBOT — RED TAXI

Based on HUMOBOT; the source park is unchanged. One Toshkent office, no region
selection and no contest. Driver documents go to the application group with
Ready / Progress / Incomplete photos / Other park / Delete / ZIP controls.
Ready archives before source cleanup; Delete removes only that application.
Queue moves preserve confirmed message IDs, progress and OCR state.

Contacts: +998 55 515 00 17, @Wb_Red_taxi. Office address, map and photo are
pending. Add OFFICE_ADDRESS/OFFICE_LANDMARK/OFFICE_MAP_URL and optionally
bot/templates/office.jpg when provided. No old park photos or state are copied.

## Google Sheets

Brand and Spectre forms are automatically queued after Telegram delivery;
no approval button is required. Driver identity documents and OCR results are
NOT exported to Sheets. Plates lose whitespace and become uppercase.
The encrypted outbox retries every 30 seconds and records confirmed exports.

1. Supply a workbook owned by this park. Open its Apps Script project.
2. Paste integrations/brand_sheets.gs. Set Script Properties SPREADSHEET_ID
   and SHEETS_SECRET (a private random string of at least 32 characters).
3. Deploy as Web app, execute as the owner, access Anyone.
4. Set BRAND_SHEETS_WEBHOOK_URL to the /exec URL and BRAND_SHEETS_SECRET
   to exactly the same private value. Never paste the secret into chat or Git.
5. Restart redbot. The receiver creates Brend and Spectre tabs, verifies HMAC
   signatures and timestamps and deduplicates by the persistent RD application code.

Until the actual workbook and deployment are configured, Sheets is NOT live;
Telegram forms remain usable and the pending exports are retained.
Use a dedicated RED workbook, not an existing client's workbook.

## Deployment

Python 3.11+ and a Linux systemd server:

```bash
cd /root/REDBOT
cp .env.example .env
chmod 600 .env
python3 scripts/set_token.py
python3 -m venv venv
venv/bin/pip install -r requirements.txt
bash deploy.sh
bash scripts/setup_neural_ocr.sh
```

The OCR installer installs RapidOCR and synthetic-checks it before choosing
rapid mode. It restarts only redbot, never HUMOBOT or other bot services.
OCR is local extraction assistance, not document authenticity verification.
Unreadable/conflicting fields must be checked by the operator against the photo.
Source photos are delivered before background extraction. No external AI key
or cloud inference is needed. Local OCR accuracy still requires real deployment tests.

Keep runtime/ and its bot_persistence.key during every update. Never copy an
old park's credentials, database, state or Telegram file IDs. Updates must use
the same PERSIST_DIR. Preserve the state, encryption key, application number
SQLite database and .env in a private server backup before upgrades.

```bash
set -a; . ./.env.example; set +a
venv/bin/python -m unittest discover -s tests -v
node tests/test_sheets_receiver.js
```
