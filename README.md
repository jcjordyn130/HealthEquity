# HealthEquity
A small scraper for HealthEquity HSA accounts that is as automated as it can be

TL;DR: HealthEquity uses OAuth and the access_token only lasts for 15 minutes.

They also do some browser checks so WebAuthn has a non-zero chance of failing and requiring a refresh before trying to login again.

They don't mint a refresh_token and they use a non-standard token refreshing system, so this is the easiest way I've found to do it.

This script just opens a Selenium browser window for you to login, grabs the OAuth key, then saves it into a `shelve` database.

The default main just prints the HSA summary object.