# CVDB

[![CI](https://github.com/jarnoln/cvdb/actions/workflows/ci.yml/badge.svg)](https://github.com/jarnoln/cvdb/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/jarnoln/cvdb/branch/master/graph/badge.svg)](https://codecov.io/gh/jarnoln/cvdb)

CV database for storing and displaying CVs and resumes. There are many like it, but this one is mine.

 - CVs and resumes can be uploaded in [JSON resume format](https://github.com/jsonresume)
   ([examples](https://github.com/jarnoln/cvdb/tree/master/examples))
 - They can be exported as HTML and PDF
 - Can choose CSS file to be used for styling the CV or write your own CSS
 - [Open source](https://github.com/jarnoln/cvdb/)
   ([MIT licence](https://github.com/jarnoln/cvdb/blob/master/LICENSE))

Sources at [GitHub](https://github.com/jarnoln/cvdb).
Running instance at [cvdb.fi](https://cvdb.fi).

Using
-----
 - [Python](https://www.python.org/) and [Django](https://www.djangoproject.com/)
 - [Behave](http://pythonhosted.org/behave/),
   [behave-django](https://behave-django.readthedocs.io/) and
   [Selenium](http://www.seleniumhq.org/) for functional testing
 - [GitHub](https://github.com/jarnoln/cvdb/) for version control
 - [Ansible](https://www.ansible.com/) for provisioning servers
 - [GitHub Actions](https://github.com/jarnoln/cvdb/actions) for test automation and deployments
 - [codecov.io](https://codecov.io/gh/jarnoln/cvdb) for test coverage tracking
 - [JSON resume](https://github.com/jsonresume) as reference resume format 
 - [PyCharm](https://www.jetbrains.com/pycharm/) as IDE
 - [Obey the testing goat](https://www.obeythetestinggoat.com/) for guidance and inspiration

Deploy
------------
Every push to master is tested and then deployed to [cvdb.fi](https://cvdb.fi)
by [GitHub Actions](https://github.com/jarnoln/cvdb/blob/master/.github/workflows/ci.yml).
If deploying fails, server goes back to previous version.

To set up a new server (Debian 13):

 1. [Install Ansible](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)
 2. Point DNS to the server and set its address in ansible/inventory,
    .github/workflows/ci.yml and .github/known_hosts
 3. Create SSH key for deployments. Put public key to ansible/deploy_key.pub and
    private key to GitHub Actions secret DEPLOY_SSH_KEY.
 4. Provision the server:

        ansible-playbook -i ansible/inventory ansible/provision-deb.yaml

 5. Push to master, or deploy a commit by hand on the server:

        sudo -u django cvdb-deploy FULL_COMMIT_HASH

 6. Create admin user on the server:

        cd /srv/cvdb/source
        sudo -u django ../virtualenv/bin/python manage.py createsuperuser

Database is backed up to /srv/cvdb/backups before each deployment.

Set up development environment
------------------------------

Get sources:

    git clone https://github.com/jarnoln/cvdb.git

Create virtual environment and install Python packages:

    python -m venv venv
    source ./venv/bin/activata
    pip install -r requirements.txt

Generate site config:

    python cvdb/generate_site_config.py cvdb/site_config.py

Initialize DB:

    ./manage.py migrate

Run tests:

    ./manage.py test

If tests pass, you should be good to go.

If you change models, create migrations and commit them:

    ./manage.py makemigrations

Run development server:

    ./manage.py runserver

Now should be able to see CVDB in your browser at http://127.0.0.1:8000/

Emails are printed to console unless mail server is defined in cvdb/site_config.py:

    EMAIL_HOST = 'smtp.example.com'
    EMAIL_HOST_USER = 'user'
    EMAIL_HOST_PASSWORD = 'password'
