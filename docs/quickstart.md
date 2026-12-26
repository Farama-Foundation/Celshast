# Quickstart

Install Celshast in the Python environment you use to build your Sphinx site.

```sh
python -m pip install celshast
```

In `docs/conf.py`, set the theme and the title readers will see in the header.

```python
html_theme = "celshast"
html_title = "My project"
```

## Preview the site

From the project root, build the documentation and serve the generated files.

```sh
python -m sphinx -b dirhtml docs docs/_build/dirhtml
python -m http.server 8001 --bind 127.0.0.1 --directory docs/_build/dirhtml
```

Open [the local preview](http://127.0.0.1:8001/) and check the title, sidebar and search.
Press `Ctrl+C` to stop the server.

See [Customisation](customisation/index.md) to add a logo, set colours or link each page to its source.
