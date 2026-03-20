import os
import sys
import django

sys.path.insert(0, os.path.abspath('..'))
os.environ['DJANGO_SETTINGS_MODULE'] = 'news_project.settings'
django.setup()

project = 'Capstone Project'
author = 'Yolanda'
release = '1.0'

extensions = []
html_theme = 'sphinx_rtd_theme'
