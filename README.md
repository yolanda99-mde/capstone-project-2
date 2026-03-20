# Capstone Project – Consolidation

## Overview

Django application containerised with Docker and documented using Sphinx.

## Setup

Install dependencies:

pip install -r requirements.txt

Run migrations:

python manage.py migrate

Run server:

python manage.py runserver

## Docker

docker build -t capstone-project .
docker run -p 8000:8000 capstone-project

## Documentation

cd docs
sphinx-build -b html . \_build/html

# Capstone Project – Consolidation

GitHub Repository:
https://github.com/yolanda99-mde/capstone-project
