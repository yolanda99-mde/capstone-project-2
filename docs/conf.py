"""Sphinx configuration for the News Application project."""

import os
import sys

import django

# Add the Django project root to the Python path so Sphinx can import the modules
sys.path.insert(0, os.path.abspath("../news_project"))

# Point Django at the correct settings module before calling django.setup()
os.environ["DJANGO_SETTINGS_MODULE"] = "news_project.settings"

django.setup()

# -- Project information -----------------------------------------------------
project = "News Application"
author = "Yolanda"
release = "1.0.0"
copyright = "2025, Yolanda"

# -- General configuration ---------------------------------------------------
extensions = [
    "sphinx.ext.autodoc",       # Pull docstrings automatically from source
    "sphinx.ext.viewcode",      # Add links to highlighted source code
    "sphinx.ext.napoleon",      # Support Google and NumPy style docstrings
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Options for HTML output -------------------------------------------------
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]

# -- autodoc options ---------------------------------------------------------
autodoc_member_order = "bysource"
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}
