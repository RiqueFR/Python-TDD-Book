import random
from os import path

from fabric import task

HOST = "listafodadohenrique.com"
REPO_URL = 'git@github.com:RiqueFR/Python-TDD-Book.git'

VISIBLE_CHARS = (
    r"""!#$%&()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOP"""
    r"""QRSTUVWXYZ[\]^_abcdefghijklmnopqrstuvwxyz{|}~"""
)

KEY_SIZE = 64

@task(
    default=True,
    hosts=[HOST],
    optional="domain",
    help={
        "domain": {
            "The virtualhost domain of the deploy. This is the way to"
            " switch between environments: (stage and production)"
        }
    }
)
def deploy(con, domain="listafodadohenrique.com"):
    site_folder = f"/home/{con.user}/sites/{domain}"
    source_folder = path.join(site_folder, "source")
    #_nginx_setup(con, site_folder, domain)
    #_python_setup(con)
    _create_directory_structure_if_necessary(con, site_folder)
    _get_latest_source(con, source_folder)
    _update_settings(con, source_folder, domain)
    #_create_dotenv(con, site_folder, domain)
    _update_virtualenv(con, source_folder)
    #_configure_systemd_gunicorn_service(con, site_folder, source_folder, domain)
    _update_static_files(con, source_folder)
    _update_database(con, source_folder)

def _create_directory_structure_if_necessary(con, site_folder):
    for subfolder in ('database', 'static', 'source', 'virtualenv'):
        # create all folders
        con.run(f"mkdir -p {site_folder}/{subfolder}", echo=True)

def _get_latest_source(con, source_folder):
    # get the local git verion
    current_commit = con.local("git log -n 1 --format=%H").stdout

    # see if .git exists
    if con.run(f"test -d {source_folder}/.git", warn=True).ok:
        # if exists pull the last commits
        with con.cd(source_folder):
            con.run("git fetch", echo=True)
    else:
        # if not clone the REPO
        con.run(f"git clone {REPO_URL} {source_folder}", hide=False)

    # ensure the files are in the right version
    with con.cd(source_folder):
        con.run(f"git reset --hard {current_commit}", echo=True)

def _update_settings(con, source_folder, site_name):
    settings_path = path.join(source_folder, "superlist/settings.py")
    con.run(f"sed -i -e 's/DEBUG = True/DEBUG = False/' {settings_path}", echo=True)
    #sed(settings_path, "DEBUG = True", "DEBUG = False")
    con.run(f"""sed -i -e 's/ALLOWED_HOSTS = .*$/ALLOWED_HOSTS = ["{site_name}"]/' {settings_path}""", echo=True)
    #sed(settings_path,
    #    'ALLOWED_HOSTS =.+$',
    #    f'ALLOWED_HOSTS = ["{site_name}"]'
    #)
    secret_key_file = path.join(source_folder, "superlist/secret_key.py")
    if con.run(f"test -e {secret_key_file}", warn=True).failed:
        key = "".join(random.SystemRandom().choice(VISIBLE_CHARS) for _ in range(KEY_SIZE))
        #append(secret_key_file, f'SECRET_KEY = {key}')
        con.run(f'''echo "SECRET_KEY = '{key}'" >> {secret_key_file}''', echo=True)
    #append(settings_path, '\nfrom .secret_key import SECRET_KEY')
    con.run(f'echo "\nfrom .secret_key import SECRET_KEY" >> {settings_path}', echo=True)

def _update_virtualenv(con, source_folder):
    virtualenv_folder = path.join(source_folder, "../virtualenv")
    pip = path.join(virtualenv_folder, "bin/pip3")
    if con.run("test -d {pip}", warn=True).failed:
        con.run(f"python3 -m venv {virtualenv_folder}") #create the virtualenv
        con.run(f"{pip} install -U pip") #update pip
    # update/install the libs
    con.run(f"{pip} install -r {path.join(source_folder, 'requirements.txt')}")

def _update_static_files(con, source_folder):
    # get python env path
    python_path = path.abspath(path.join(source_folder, "../virtualenv/bin/python3"))
    with con.cd(source_folder):
        # copy static files to correct folder using django
        con.run(f"{python_path} manage.py collectstatic --noinput")

def _update_database(con, source_folder):
    # get python env path
    python_path = path.abspath(path.join(source_folder, "../virtualenv/bin/python3"))
    with con.cd(source_folder):
        con.run(f"{python_path} manage.py migrate --noinput")
