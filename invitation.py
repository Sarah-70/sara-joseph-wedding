# Personalize your invitation here. Change only the text between quotation marks.
# Save, then click Reload on PythonAnywhere's Web tab.
names = "Sara & Joseph"
date = "2027-06-27"          # year-month-day
ceremony_time = "16:30"      # 24-hour clock, used for the countdown
venue = "Rollins Mansion"
address = "2801 Fleur Dr"
city = "Des Moines, Iowa"

# Your public web address (used for the link preview card)
site_url = "https://sarzmnd.pythonanywhere.com"
# Message you copy from /admin and send with the link
share_message = "We would love for you to celebrate with us on June 27, 2027 at Rollins Mansion. Please open your invitation and RSVP here:"

# Cover page
invited = "You are invited to the wedding of"
open_button = "Open invitation"

# Second page (embroidery hoop)
together = "Together with our families"

# Timeline: (title, time, short line). Five rows match the five embroidered icons.
timeline_title = "Order of the Day"
timeline = [
    ("Guest Arrival", "4:00 PM", "Find your seat and settle in"),
    ("Ceremony", "4:30 PM", "We say our vows"),
    ("Cocktail Hour", "5:00 – 6:00 PM", "Drinks and hors d'oeuvres"),
    ("Dinner", "6:00 – 7:00 PM", "Seated dinner and toasts"),
    ("Reception", "7:00 – 10:30 PM", "Dancing and celebration"),
]

# Dress code: shown in the space between the mansion and the guests
attire_title = "Semi-Formal"
attire_lines = ["Midi or maxi dresses", "Suits or dress shirts", "Dress up and feel comfortable"]  # the last line is shown in script

# Registry
registry_url = ""  # Paste an https:// registry link between the quotes.
registry_label = "Visit our registry"
registry_pending = "Registry links will be shared here soon."
registry_note = "If you would like to honor us with a gift, our registry is below."

# RSVP wording. {name} becomes the guest's first name, {guest} their plus one's first name.
rsvp = dict(
    kick="We hope you can join us",
    card="Kindly reply",
    deadline="by May 1, 2027",
    intro="A few short questions, one at a time.",
    open="Begin your RSVP",
    edit="Update my RSVP",
    name="May we have your name?",
    question="Lovely to hear from you, {name}. Will you celebrate with us on June 27?",
    yes="Joyfully accepts",
    no="Regretfully declines",
    plus="Will your plus one be joining you?",
    together="Yes, my plus one is coming",
    solo="No, just me",
    companion="Wonderful. What is your plus one's name?",
    food="{name}, do you have any food allergies or dietary restrictions?",
    food2="Does {guest} have any food allergies or dietary restrictions?",
    food_detail="Please tell us what to avoid",
    music="What song will get you on the dance floor, {name}?",
    music_hint="We'll ask the DJ to play it",
    music2="And {guest}'s song request?",
    review="Here is your reply",
    next="Continue", skip="Skip", back="Back", save="Send reply", close="Close",
    thanks="Thank you, {name}",
    accepted="We can't wait to celebrate with you on June 27!",
    declined="You will be missed, and we are grateful you let us know.",
    error="Your reply didn't go through. Please try again.",
)
