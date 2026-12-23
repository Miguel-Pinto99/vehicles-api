# Translations

Start by configuring the `LANGUAGES` settings in `base.py`, by uncommenting the languages you want to support. Then run this to put the translation strings in this folder:

```bash
docker compose -f docker-compose.local.yml run --rm django python manage.py makemessages --all --no-location
```

This should create a `django.po` file (PO means Portable Object) for each locale, at `<locale name>/LC_MESSAGES/django.po`. Each translatable string in the codebase is collected as a `msgid`, and its translation goes in `msgstr`, for example:

```po
msgid "users"
msgstr "utilisateurs"
```

When all translations are done, compile them into `.mo` files (MO means Machine Object). These binary files are what the application uses:

```bash
docker compose -f docker-compose.local.yml run --rm django python manage.py compilemessages
```

Note that the `.po` files are NOT used by the application directly, so if the `.mo` files are out of date, the content won't appear as translated even if the `.po` files are up-to-date.

## Production

The production image runs `compilemessages` automatically at build time, so you only need to keep the translated source files (PO) up to date.

## Add a new language

1. Update the [`LANGUAGES` setting](https://docs.djangoproject.com/en/stable/ref/settings/#std-setting-LANGUAGES) to your project's base settings.
2. Create the locale folder for the language next to this file, e.g. `fr_FR` for French. Make sure the case is correct.
3. Run `makemessages` (as instructed above) to generate the PO files for the new language.
