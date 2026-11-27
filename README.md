# TachiyomiSY with sync on leaving reader

Every night this repo checks for a new TachiyomiSY preview (SY 1.13.2 stable fails to restore backups with "database is locked"; previews fix it). When there is one, it adds one change and publishes an APK here. Your phone updates from these releases with Obtainium.

The change: when you leave the reader (back, home, or screen off), TachiyomiSY syncs right away, so your laptop gets the exact page. It runs when "Sync on chapter read" is on. See `josh/apply.py`.

If a new release breaks the change, nothing is published. Your phone keeps the last good build, and an issue opens in this repo.

## One-time setup
1. Create a new public repo on GitHub, for example `tachiyomisy-josh`, and upload this folder's contents.
2. Make a signing key on the laptop. It must stay the same forever, or Android refuses updates. Keep `josh.jks` backed up.
   ```powershell
   keytool -genkeypair -v -keystore josh.jks -alias josh -keyalg RSA -keysize 4096 -validity 36500 -dname "CN=Josh"
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("josh.jks")) | Set-Clipboard
   ```
   `keytool` comes with Android Studio or any JDK.
3. In the repo, Settings, Secrets and variables, Actions, add `SIGNING_KEY` (paste the clipboard), `KEY_ALIAS` (`josh`) and `KEY_PASSWORD` (the password you typed).
4. Actions tab, "Build TachiyomiSY (Josh)", Run workflow. The first build takes about 15 minutes.

## On the phone
1. Back up the official TachiyomiSY. Settings, Data and storage, Create backup.
2. Install Obtainium, add this repo's URL, and install the APK. It appears as a second TachiyomiSY app next to the official one.
3. Restore the backup in the new app. Set up sync, and turn on "Sync on chapter read".
4. When it works, uninstall the official app. Obtainium checks for updates and installs new builds.
