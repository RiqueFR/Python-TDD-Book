Provisioning a new site
=======================

## Required packages:
* nginx
* Python 3.6
* virtualenv + pip
* Git

eg, on Ubuntu:

	sudo add-apt-repository ppa:fkrull/deadsnakes
	sudo apt update
	sudo apt install nginx git python3 python3-venv python3-pip

## Nginx Virtual Host config

* see nginx.template.conf
* replace SITENAME with, e.g., staging.my-domain.com

## Systemd service

* see gunicorn-systemd.template.service
* replace SITENAME with, e.g., staging.my-domain.com

## Folder structure:
Assume we have a user at /home/username

/home/username
└── sites
	└── staging
		├── database
		├── source
		├── static
		└── virtualenv
