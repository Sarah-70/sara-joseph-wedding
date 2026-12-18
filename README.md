# Sara & Joseph • Wedding website
Use Python 3.11 or newer. Extract the ZIP. Open a terminal in the folder containing app.py. On Windows run

    py -m pip install -r requirements.txt
    py app.py

On macOS or Linux replace py with python3. Enter a long private password at the prompt (typing is invisible). Visit http://127.0.0.1:8080/admin and add one invitation per line, leaving plus-ones for guests to enter. Expand a name and preview the invitation. Use unique names for guests with identical names. The general invitation is at http://127.0.0.1:8080/. Stop with Ctrl+C. Each restart signs you out and prompts for a new password unless ADMIN_PASSWORD is set.

## Customize
Edit invitation.py and restart. Add JPG, PNG or WebP images to static/photos in alphabetical order. They rotate every five seconds unless reduced motion is enabled. Center portraits work best. Only use photos you want public. Remove location metadata first. Change colors and spacing in static/wedding.css and layout in templates/invite.html and motion in static/wedding.js.
Set registry_url to an external HTTPS registry. Check its transaction history and manually enter received gifts in the dashboard. No payment processing or automatic reconciliation is included.

## Before inviting anyone
Local links work only on your computer. Deploy on a Python host with persistent storage, one running instance, and HTTPS. Install requirements.txt and run python app.py. Set HOST=0.0.0.0, HTTPS=1, DATA_DIR to a private persistent disk directory and ADMIN_PASSWORD to a strong unique secret through the host's secret settings. PORT defaults to 8080. Enforce HTTPS, limit login attempts at the proxy and disable request path logging because links contain private tokens. Back up wedding.db securely while stopped. Never put the database in static or publish it with the source.
Open /admin on your public domain before copying links. Send each guest only their own link. Anyone who receives a forwarded link can read and change that guest's reply. Replace a compromised link in the dashboard. The general invitation and photos are public. Test with a sample guest before using real data.
Run python test_app.py for isolated checks using a temporary database.

## Embroidered edition
The RSVP button appears on personal links. Preview one from the dashboard to test the complete flow. Each invitation permits one optional companion. Declining saves immediately under the invited name. Accepting saves on the last step and scrolls to the registry. A new response replaces the previous answers. Only share a link with the intended guest.
Edit the five timeline pairs in invitation.py, keeping short labels and times to fit the embroidered icons. Edit rsvp, attire and registry_url in the same file. Restart after changes. To upgrade, stop the old app, back up private/wedding.db, then copy it into the new private folder before launching.

## Portrait edition
The cover starts with the embroidered portrait. Extra album images crossfade when motion is enabled. The names and date are live text. The invitation opens by scrolling to the venue. Reduced motion preferences disable movement. Change animation timing in static/wedding.css. The floral frame surrounds the RSVP.
