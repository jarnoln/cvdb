# CVDB

Django site for storing and showing CVs, running at https://cvdb.fi. CVs are
uploaded in JSON resume format and exported as HTML and PDF. See README.md for
setup and deployment.

**Every push to master is deployed to production.** Work on a branch and open a
pull request. Do not push to master or merge without permission.

## Layout

- `cvdb/`: settings and root URLs
- `viewcv/`: CV models, pages, upload and PDF export
- `users/`: signup, login and profiles, built on `django.contrib.auth`
- `api01/`: JSON API and `create_resume()`, which the upload page also uses
- `features/`: browser tests (behave)
- `ansible/`: server provisioning and the deploy script
- `examples/`: sample CVs and stylesheets

## Commands

First time, in a virtual environment (Python 3.12 or newer):

    pip install -r requirements.txt
    python cvdb/generate_site_config.py cvdb/site_config.py
    ./manage.py migrate

Before opening a pull request:

    ./manage.py makemigrations --check --dry-run
    ./manage.py test

The full test suite takes a couple of minutes. To run one module:

    ./manage.py test viewcv.tests.test_cv

- WeasyPrint needs the system library Pango. Without it even `manage.py` fails,
  with `cannot load library 'libpango-1.0-0'`. If you can not install it, use a
  Debian 13 container, which is also what production runs.
- `./manage.py behave` needs Chrome and `selenium`, which is not in
  requirements.txt. CI does not run these tests, so run them when changing login,
  signup or navigation.

## Conventions

- Add tests for changes, in the `tests/` directory of the app. Use `ExtTestCase`
  from `users/tests/ext_test_case.py` when you need a logged in user.
- Commit migrations with model changes. Deploying only runs `migrate`, and a
  rollback does not undo migrations, so keep them compatible with the previous code.
- Pin exact versions in requirements.txt. Avoid new dependencies when Django or
  the standard library is enough.
- An end date with year 1337 means "still ongoing".
- The About page shows README.md, so it is visible to site visitors.

## Security

Signup is open, so treat everything in a CV as untrusted.

- Never use `|safe` on user text. Use `clean_html`, and `web_url` for links
  (`viewcv/templatetags/cv_html.py`).
- Create PDFs only with `html_to_pdf()` in `viewcv/pdf.py`. It stops WeasyPrint
  from reading local files and internal addresses. Do not write exports to disk.
- Being logged in is not permission: check the owner or the public flag. Return
  404 for what the user may not see.
- Show account email addresses only to the user and to staff.
- The repository is public. Never commit `cvdb/site_config.py`, `db.sqlite3` or
  private keys, and keep details of unfixed security holes out of commits, issues
  and pull requests.

## Production

- Debian 13, nginx, gunicorn and SQLite, in `/srv/cvdb`. The database and
  `site_config.py` are inside the `source` checkout there but not in git: never
  run `git clean -x` in it.
- Change server configuration in `ansible/`, not by hand. Merging does not apply
  it: the playbook has to be run separately.
- New settings in `site_config.py` need a default in `settings.py`, because
  deploying does not update that file on the server.
- There is no mail server yet, so production discards all emails and hides
  "Forgot Password?".
