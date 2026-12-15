"""
EDIT THIS FILE TO CHANGE YOUR WEBSITE.

Every word guests see is in this file: the cover, venue, attire note,
timeline, every RSVP question, and the registry. Save the file and
restart the app (or click Reload on your host) to see the change.

Lines marked  # TODO  are placeholders to replace.
"""
import os

# ---------------------------------------------------------------------------
# Secrets (set as environment variables on your host; never put real ones here)
# ---------------------------------------------------------------------------
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "change-me")      # password for /admin
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-this-key")
GUEST_ACCESS_CODE = os.environ.get("GUEST_ACCESS_CODE", "")          # "" = open site; e.g. "JUNE27"

# ---------------------------------------------------------------------------
# Page 1: cover (names and date inside the orchid frame)
# Photos in static/photos/ rotate inside the arch. Add more to make it a slideshow.
# ---------------------------------------------------------------------------
COUPLE = {"partner1": "Sara", "partner2": "Joseph"}

COVER = {
    "eyebrow": "",                       # small line above the names, e.g. "We're getting married"
    "names": "Sara & Joseph",
    "date": "June 27, 2027",
    "place": "Des Moines, Iowa",         # "" to hide
    "show_countdown": True,
    "countdown_text": "{days} days to go",
}
# Used by the countdown. Keep -05:00 (Central Daylight Time in June).
WEDDING_DATETIME_ISO = "2027-06-27T16:30:00-05:00"

# Show the envelope that opens when the site first loads.
OPENING_ANIMATION = True

# ---------------------------------------------------------------------------
# Page 2: venue
# ---------------------------------------------------------------------------
VENUE = {
    "heading": "The Venue",
    "name": "Rollins Mansion",
    "address_line1": "2801 Fleur Dr",
    "address_line2": "Des Moines, IA",
    "map_query": "Rollins Mansion, 2801 Fleur Dr, Des Moines, IA",
    "map_button": "Open in Maps",
}

# ---------------------------------------------------------------------------
# Page 3: attire (small sentence written under the figures)
# ---------------------------------------------------------------------------
ATTIRE_NOTE = ("We kindly ask that you join us in semi-formal attire: "
               "suits or blazers, and cocktail or midi-length dresses.")

# ---------------------------------------------------------------------------
# Page 4: timeline
# Keep exactly 5 rows to use the illustrated card. The rows line up with the
# pictures: easel, arch, glasses, plate, disco ball.
# With any other number of rows, a plain card with the mansion is used instead.
# "PM"/"AM" are shown in small capitals automatically.
# ---------------------------------------------------------------------------
TIMELINE = [
    ("Welcome", "4:00 PM"),
    ("Ceremony", "4:30 PM"),
    ("Cocktail", "5:00 – 6:00 PM"),
    ("Dinner", "6:00 – 7:00 PM"),
    ("Reception", "7:00 – 10:30 PM"),
]
TIMELINE_TEXT_SCALE = 1.0     # make the timeline writing bigger (1.1) or smaller (0.9)

# ---------------------------------------------------------------------------
# Page 5: RSVP (asked one question at a time)
# {name} = guest's name, {plus_one} = their guest's name, {deadline} = DEADLINE_TEXT
# ---------------------------------------------------------------------------
RSVP_DEADLINE = "2027-05-01"           # TODO: YYYY-MM-DD, or None to keep RSVP open
RSVP_DEADLINE_TEXT = "May 1, 2027"     # TODO: how the date is written on the site
ALLOW_PLUS_ONE = True                  # False = the plus-one questions are skipped

RSVP_TEXT = {
    "title": "Kindly Reply",
    "intro": "Your presence would mean the world to us.\nPlease let us know by {deadline}.",
    "start_button": "Respond",
    "change_note": "Need to change your reply? Simply respond again with the same name.",

    "q_attending": "Will you be celebrating with us?",
    "yes_button": "Joyfully accepts",
    "no_button": "Regretfully declines",

    # If they decline
    "q_name_decline": "May we have your name?",
    "q_note_decline": "Would you like to leave us a few words?",
    "decline_title": "You will be missed",
    "decline_message": ("Thank you for letting us know, {name}. We will be thinking of you "
                        "on our day, and we hope to celebrate together soon."),

    # If they accept
    "q_name": "May we have your full name?",
    "name_hint": "As written on your invitation",
    "q_plus_one": "Will you be bringing a plus one?",
    "plus_one_yes": "Yes, with a guest",
    "plus_one_no": "Just me",
    "q_plus_one_name": "What is your guest's full name?",
    "q_dietary": "Do you have any allergies or dietary restrictions?",
    "q_plus_one_dietary": "Does {plus_one} have any allergies or dietary restrictions?",
    "dietary_hint": "Let us know, or tap None",
    "none_button": "None",
    "q_music": "What song will get you on the dance floor?",
    "q_plus_one_music": "And a song {plus_one} would love to hear?",
    "music_hint": "Song and artist",
    "accept_title": "We can't wait to celebrate with you!",
    "accept_message": "Thank you, {name}. Your reply has been received.",
    "to_registry": "Continue to our registry",

    # Buttons and messages
    "next": "Continue",
    "back": "Back",
    "skip": "Skip",
    "submit": "Send my reply",
    "sending": "Sending…",
    "error": "Something went wrong. Please try again.",
    "name_required": "Please enter your name.",
    "closed": "Our RSVP has closed. Please reach out to us directly.",
}

# ---------------------------------------------------------------------------
# Page 6: registry (written under "we are registered at:")
# id: short unique word. goal: optional dollar goal, shown only on YOUR dashboard.
# ---------------------------------------------------------------------------
REGISTRY_LINKS = [                                     # TODO: replace with your real links
    {"id": "zola", "label": "Zola", "note": "Our wedding registry",
     "url": "https://www.zola.com/registry/your-registry", "goal": 0},
    {"id": "honeymoon", "label": "Honeymoon Fund", "note": "Venmo @your-handle",
     "url": "https://venmo.com/u/your-handle", "goal": 3000},
]
GIFT_LINK_TEXT = "Sent a gift? Let us know"
GIFT_FORM_TEXT = {
    "title": "Thank you for your gift",
    "intro": "Let us know what you sent so we can thank you properly. Only we can see this.",
    "name": "Your name",
    "where": "Where did you give?",
    "amount": "Amount ($, optional)",
    "note": "A note for us (optional)",
    "submit": "Send",
    "thanks": "Thank you! Your kindness means so much to us.",
}

# ---------------------------------------------------------------------------
# Colors (taken from your artwork)
# ---------------------------------------------------------------------------
THEME = {
    "background": "#F3E9DC",   # linen
    "paper": "#FBF6EE",
    "plum": "#6B1E3B",
    "gold": "#B08A47",
    "sage": "#6F7B4F",
    "text": "#4A2B36",
    "muted": "#8A7368",
}
