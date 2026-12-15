# Sara & Joseph wedding app

A phone-first wedding website in Python (Flask), built on your embroidered artwork.

**Guests swipe through six pages:**
1. **Cover.** Your names and date inside the orchid frame, with your photo in a gold arch.
2. **Venue.** The mansion, the address and an "Open in Maps" button.
3. **Attire.** The semi-formal card, with your sentence written under the figures.
4. **Schedule.** The illustrated timeline. The words and times come from `config.py`.
5. **RSVP.** One question at a time:
   - Declines: name, an optional note, then a kind message.
   - Accepts: name, plus one (yes/no), the guest's name, dietary needs for each person, a song for each person, then on to the registry.
6. **Registry.** Your registry links, plus "Sent a gift? Let us know".

**Only you see `/admin`:** charts (coming / not coming / no reply, headcount with plus-ones, replies over time, registry totals), every answer in a searchable table, gifts with a "Mark received" button, photo upload and CSV export.

---

## 1. Run it on your computer (Windows)

```powershell
cd wedding-app
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:ADMIN_PASSWORD="pick-a-strong-password"
python app.py
```

Guest site: http://127.0.0.1:5000. Your dashboard: http://127.0.0.1:5000/admin.

To try it on your phone, keep it running and open `http://<your-computer-IP>:5000` on the same Wi-Fi (`ipconfig` shows the IP).

## 2. Change the words

Everything is in **`config.py`**. Save, then restart the app.

| What | Setting |
|---|---|
| Names, date, place, countdown | `COVER` |
| Venue name, address, map | `VENUE` |
| Sentence under the attire card | `ATTIRE_NOTE` |
| Timeline words and times | `TIMELINE` (5 rows match the 5 pictures) |
| Timeline text size | `TIMELINE_TEXT_SCALE` |
| Every RSVP question, button and message | `RSVP_TEXT` |
| RSVP deadline, plus-ones on/off | `RSVP_DEADLINE`, `RSVP_DEADLINE_TEXT`, `ALLOW_PLUS_ONE` |
| Registry links | `REGISTRY_LINKS` (up to 3 fit on the card) |
| Gift form wording | `GIFT_LINK_TEXT`, `GIFT_FORM_TEXT` |

In the RSVP text, `{name}` becomes the guest's first name and `{plus_one}` becomes their guest's first name.

The timeline writing is drawn by the site in the card's font (Cormorant Garamond italic). The original text was removed from the picture, so whatever you type in `TIMELINE` appears in the same place. Long words shrink automatically to fit. If you use more or fewer than 5 rows, a plain version of the card is used, because the 5 pictures cannot move.

## 3. Photos

- **Cover photo:** files in `static/photos/` show inside the arch. Add more and they rotate every 5 seconds. Upload them from `/admin` or copy them into the folder. Files show in name order (`01-…`, `02-…`).
- **Artwork:** the embroidered cards are in `static/art/`. To swap one, keep the same file name and shape.

## 4. Preview the dashboard with fake guests

```powershell
python seed_demo.py
$env:DB_PATH="data/demo.db"; $env:GUEST_LIST_PATH="data/demo_guest_list.csv"; python app.py
```

This uses a separate demo database. Close PowerShell to go back to your real data.

## 5. Track who hasn't replied (optional)

Copy `data/guest_list.example.csv` to `data/guest_list.csv` and list your invitations (`name, household, invited_count, email`). A reply matches when the RSVP name or plus-one name equals `name` or `household`. Capitals, spaces and punctuation are ignored. Anyone unmatched shows under **No reply**.

## 6. Registry and payments

The site does not take payments. Guests use your Zola, Venmo or other links, then tap **Sent a gift? Let us know**. That entry appears on your dashboard. Tick **Mark received** once the gift arrives.

## 7. Privacy

| Environment variable | What it does |
|---|---|
| `ADMIN_PASSWORD` | Your dashboard password. The dashboard warns you while it is `change-me`. |
| `SECRET_KEY` | Any long random text: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `GUEST_ACCESS_CODE` | Optional. Guests must type this code (e.g. `JUNE27`) before seeing the site. |

Guests never see other guests' answers or gifts.

## 8. Put it online

Netlify hosts static sites only, so it cannot run this Python app. Use a Python host such as PythonAnywhere or Render, on a plan with a **persistent disk** (replies are saved in `data/wedding.db`).

1. Push this folder to your private GitHub repo. `.gitignore` keeps the database and guest list out.
2. Create a Python/Flask web app on the host from the repo and install `requirements.txt`.
3. Set `ADMIN_PASSWORD` and `SECRET_KEY` (and `GUEST_ACCESS_CODE` if wanted).
4. Start command, if asked: `gunicorn app:app`.

Download the CSVs from `/admin` now and then as a backup.

## Files

```
config.py            all wording, dates, links and colors
app.py               pages, saving replies, admin
charts.py            dashboard charts (Plotly)
seed_demo.py         fake data for previewing the dashboard
templates/index.html the six guest pages and the RSVP steps
templates/admin.html your dashboard
static/style.css     where text sits on each artwork, look and feel
static/app.js        RSVP steps, envelope, photo rotation, text fitting
static/art/          embroidered artwork (timeline text removed)
static/photos/       cover photos
static/fonts/        Cormorant Garamond and Pinyon Script (free OFL fonts)
data/                database and guest list (private, not in Git)
```
