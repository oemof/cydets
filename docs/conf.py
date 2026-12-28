"""Sphinx configuration of the CyDeTS documentation."""
import shutil
import sys
from pathlib import Path

import plotly
from docutils import nodes

HERE = Path(__file__).resolve().parent
# files made at build time and served with the site: plotly.js from the plotly package
GENERATED_STATIC = HERE / "_figures" / "static"
GENERATED_STATIC.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE))

import figures  # noqa: E402

from cydets import __version__  # noqa: E402

project = "CyDeTS"
author = "oemof developer group"
copyright = "2019-2026, oemof developer group"
version = release = __version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]
exclude_patterns = ["_build", "_figures"]
autodoc_member_order = "bysource"

html_theme = "furo"
html_title = f"CyDeTS v{release}"
html_theme_options = {
    "light_logo": "logo/logo_cydets.svg",
    "dark_logo": "logo/logo_cydets_darkmode.svg",
}
html_favicon = "_static/logo/logo_cydets_icon.svg"
html_static_path = ["_static", str(GENERATED_STATIC)]
html_css_files = ["figures.css"]


def add_plotly(app, pagename, templatename, context, doctree):
    """Load plotly.js on the pages with a figure only."""
    if doctree is not None and any("Plotly.newPlot" in node.astext() for node in doctree.findall(nodes.raw)):
        app.add_js_file("plotly.min.js")


def setup(app):
    # the site loads nothing from other servers: plotly.js is served with it
    shutil.copyfile(Path(plotly.__file__).parent / "package_data" / "plotly.min.js", GENERATED_STATIC / "plotly.min.js")
    # the interactive figures, written from the current code at every build
    figures.write_all(HERE / "_figures")
    app.connect("html-page-context", add_plotly)
