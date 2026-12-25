# Celshast

Celshast is the [Sphinx](https://www.sphinx-doc.org/) theme for [Farama Foundation](https://farama.org/) documentation sites. It is based on [Furo](https://github.com/pradyunsg/furo).

[Theme options](#theme-options) · [PyPI](https://pypi.org/project/celshast/) · [Contributing](CONTRIBUTING.md) · [Issues](https://github.com/Farama-Foundation/Celshast/issues) · [Farama Discord](https://discord.gg/PfR7a79FpQ)

## Install Celshast

```
pip install celshast
```

Or, for development:

```
git clone https://github.com/Farama-Foundation/Celshast.git
cd Celshast
pip install -e .
```

**Add to documentation (conf.py)**

```
html_theme = "celshast"
```

## Shared fundraiser banner

The campaign content, December schedule and dismissal behavior are served from
farama.org. Celshast places that notice above the docs header and sidebar, and
keeps fixed mobile headers below it while it is visible. Documentation sites
need to rebuild with the updated theme to receive placement changes.

## Build Documentation

To build and serve the documentation website you should go to the `docs/` directory and choose one of the following options.

**Option 1: Build once**

Build:

```
make dirhtml
OR
sphinx-build -b dirhtml . _build
```

Serve the generated website using python (you can choose other http servers):

```
python -m http.server 8001 --directory _build
```

**Option 2: Automatically build when a change is made**

Install `sphinx-autobuild`

```
pip install sphinx-autobuild
```

Build and serve using:

```
sphinx-autobuild -b dirhtml . _build
```

### Workflow to Build Docs

These examples publish documentation to GitHub Pages from the `gh-pages` branch. Adapt the installation and generation steps to your project. The versioned examples use Gymnasium.

The following code block shows an example of a `yaml` file usually named `.github/workflows/build-docs.yml` that defines the workflow.

```yaml
name: Deploy Docs
on:
  push:
    branches: [main]

permissions:
  contents: write

jobs:
  docs:
    name: Generate Website
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"

      - name: Install docs dependencies
        run: pip install -r docs/requirements.txt

      - name: Install <Project>
        run: pip install -e .

      - name: Run some auxiliary scripts, e.g. build environments docs
        run: python docs/_scripts/gen_envs_mds.py

      - name: Build
        run: sphinx-build -b dirhtml -v docs _build

      - name: Move 404
        run: mv _build/404/index.html _build/404.html

      - name: Update 404 links
        run: python docs/_scripts/move_404.py _build/404.html

      - name: Remove .doctrees
        run: rm -r _build/.doctrees

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        with:
          folder: _build
```

### Workflow to Build Docs with Versioning

Celshast supports documentation versioning using an HTML menu and GitHub Actions. Every page has a JS script that injects an `html` document with the [versions menu](https://github.com/Farama-Foundation/Celshast/blob/main/src/celshast/theme/celshast/static/versioning/versioning_menu.html), which allows updating older versions without rebuilding.

To enable the menu set the theme option to true in the `conf.py` file:

```python
html_theme_options = {
    "versioning": True,
}
```

With versioning enabled you should have three different GitHub Actions workflows (the names are just an example):

- `build-docs-dev.yml` - Build the docs based on the latest commit in the `main` branch, which is an unstable version. The build will be published in the folder `main` at the `gh-pages` branch.

```yaml
name: Build main branch documentation website
on:
  push:
    branches: [main]
permissions:
  contents: write
jobs:
  docs:
    name: Generate Website
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"

      - name: Install dependencies
        run: pip install -r docs/requirements.txt

      - name: Install Gymnasium
        run: pip install ".[atari,box2d,mujoco]"

      - name: Build Envs Docs
        run: python docs/_scripts/gen_mds.py && python docs/_scripts/gen_envs_display.py

      - name: Build
        run: sphinx-build -b dirhtml -v docs _build

      - name: Move 404
        run: mv _build/404/index.html _build/404.html

      - name: Update 404 links
        run: python docs/_scripts/move_404.py _build/404.html

      - name: Remove .doctrees
        run: rm -r _build/.doctrees

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        with:
          folder: _build
          target-folder: main
          clean: false
```

- `build-docs-version.yml` - Build the docs' latest version based on a new release (tag). The build will be published in the root folder and a folder named after the version (e.g. 1.0.3) at the `gh-pages` branch.

```yaml
name: Docs Versioning
on:
  push:
    tags:
      - "v?*.*.*"
permissions:
  contents: write
jobs:
  docs:
    name: Generate Website for new version
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"

      - name: Install docs dependencies
        run: pip install -r docs/requirements.txt

      - name: Install Gymnasium
        run: pip install ".[atari,box2d,mujoco]"

      - name: Build Envs Docs
        run: python docs/_scripts/gen_mds.py && python docs/_scripts/gen_envs_display.py

      - name: Build
        run: sphinx-build -b dirhtml -v docs _build

      - name: Move 404
        run: mv _build/404/index.html _build/404.html

      - name: Update 404 links
        run: python docs/_scripts/move_404.py _build/404.html

      - name: Remove .doctrees
        run: rm -r _build/.doctrees

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        with:
          folder: _build
          target-folder: ${{github.ref_name}}
          clean: false

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        if: ${{ !contains(github.ref_name, 'a') }}
        with:
          folder: _build
          clean-exclude: |
            *.*.*/
            main
```

- `build-manual-docs-version.yml` - Build a certain version of the documentation website based on a certain commit. The build will be published in the root folder (if the option latest is enabled) and a folder named after the version (e.g. 1.0.3) at the `gh-pages` branch.

```yaml
name: Manual Docs Versioning
on:
  workflow_dispatch:
    inputs:
      version:
        description: "Documentation version to create"
        required: true
      commit:
        description: "Commit used to build the Documentation version"
        required: false
      latest:
        description: "Latest version"
        type: boolean

permissions:
  contents: write
jobs:
  docs:
    name: Generate Website for the new version
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        if: inputs.commit == ''

      - uses: actions/checkout@v7
        if: inputs.commit != ''
        with:
          ref: ${{ inputs.commit }}

      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"

      - name: Install dependencies
        run: pip install -r docs/requirements.txt

      - name: Install Gymnasium
        run: pip install ".[atari,box2d,mujoco]"

      - name: Build Envs Docs
        run: python docs/_scripts/gen_mds.py && python docs/_scripts/gen_envs_display.py

      - name: Build
        run: sphinx-build -b dirhtml -v docs _build

      - name: Move 404
        run: mv _build/404/index.html _build/404.html

      - name: Update 404 links
        run: python docs/_scripts/move_404.py _build/404.html

      - name: Remove .doctrees
        run: rm -r _build/.doctrees

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        with:
          folder: _build
          target-folder: ${{ inputs.version }}
          clean: false

      - name: Upload to GitHub Pages
        uses: JamesIves/github-pages-deploy-action@v4
        if: inputs.latest
        with:
          folder: _build
          clean-exclude: |
            *.*.*/
            main
```

## Theme Options

### Google Analytics

To enable Google Analytics add the following theme option in the `conf.py` file.

```python
html_theme_options = {
    "gtag": "G-XXXXXXXXXX",  # Use your site's GA4 measurement ID.
}
```

The theme asks visitors to Allow or Deny analytics. Google Analytics is configured
in the page head and its script is loaded only after Allow. The choice is remembered
for that site using the existing `acceptedCookieAlert` local-storage key; returning
visitors who previously allowed analytics do not need to accept again. If browser
storage is unavailable, the choice applies only to the current page.

After updating Celshast, rebuild and deploy the documentation to apply changes to
analytics setup. Verify collection with Tag Assistant after accepting analytics;
Google Analytics diagnostics may take time to refresh.

### Donations Banner/Button

To enable the donations banner and sidebar button, add the following theme option in the `conf.py` file.

```python
html_theme_options = {
    "donations": True,
}
```

### Edit page button

To enable the edit page button, which redirects the user to the source code of the page (i.e. markdown file), add the following context dictionary to the `conf.py` script.

```python
html_theme_options = {
    "source_repository": "https://github.com/Farama-Foundation/<PROJECT>/",
    "source_branch": "main",
    "source_directory": "docs/",
}
```

### Other Theme options

```python
html_theme_options = {
    "light_logo": "img/gymnasium_black.svg",
    "dark_logo": "img/gymnasium_white.svg",
    "description": "A standard API for reinforcement learning and a diverse set of reference environments (formerly Gym)",
    "image": "img/gymnasium-github.png",
}
```

## Custom Directives

We provided a set of custom directives that enable us to keep a standard style across the different projects.

### Project Logo

This is usually used on the index page of the documentation.

````
```{project-logo} _static/gymnasium-text.png
:alt: Gymnasium Logo
```
````

### Project Heading

This is usually used on the index page of the documentation after the project logo.

````
```{project-heading}
A clean customisable Sphinx documentation theme.
```
````

## Frontmatter

### Disable Previous page and/or Next page buttons

If you don't want a certain page to have the `Next` and/or `Previous` buttons at the bottom you can disable them by adding the following variables to the front matter block of the markdown file:

- `firstpage:` - disables `Previous` button

- `lastpage:` - disables `Next` button

For example:

```
---
firstpage:
lastpage:
---
```

These switches are enabled by the presence of the field, even when its value is
empty. For reStructuredText pages, use metadata fields before the page title:

```rst
:firstpage:
:lastpage:

Page title
==========
```

### Disable page edit button for autogenerated pages

Add the following variable to the front matter block of the markdown file:

```
---
autogenerated:
---
```

### Environment Icon

To add an icon next to the page title (H1 or H2, but it needs to be the first) add the following variable to the front matter block of the markdown file:

```
---
env_icon: [path to icon]
---
```

### Farama Top Menu

The Farama Foundation top menu and the annual fundraising banner are not part of the theme. Every page loads [farama.org/assets/docs/shared.js](https://farama.org/assets/docs/shared.js), which builds the menu from the API [farama.org/api/projects.json](https://farama.org/api/projects.json) and shows the banner. Both live in the [farama.org repository](https://github.com/Farama-Foundation/farama.org) ([script](https://github.com/Farama-Foundation/farama.org/blob/main/assets/docs/shared.js), [API](https://github.com/Farama-Foundation/farama.org/blob/main/api/projects.json), [project list](https://github.com/Farama-Foundation/farama.org/blob/main/_data/projects.yml)), so a change there, such as a new project, a new logo, or a banner, is live on every docs site as soon as farama.org deploys, without a Celshast release or a docs rebuild.

Docs versions built before this script existed load it through the [versions menu](https://github.com/Farama-Foundation/Celshast/blob/main/src/celshast/theme/celshast/static/versioning/versioning_menu.html), so they need `versioning` enabled to receive header changes.

## Tutorials

We use [sphinx-gallery](https://sphinx-gallery.github.io/stable/index.html) to build the tutorials. To add `sphinx-gallery` you need to add the following code to the `conf.py` script (assuming that all tutorials are in the folder `docs/tutorials`). Don't forget to add `sphinx-gallery` to the docs requirements.

```python
extensions = [
    ...,
    "sphinx_gallery.gen_gallery",
]

# -- Generate Tutorials -------------------------------------------------

sphinx_gallery.gen_rst.EXAMPLE_HEADER = """
.. DO NOT EDIT.
.. THIS FILE WAS AUTOMATICALLY GENERATED BY SPHINX-GALLERY.
.. TO MAKE CHANGES, EDIT THE SOURCE PYTHON FILE:
.. "{0}"
.. LINE NUMBERS ARE GIVEN BELOW.

.. rst-class:: sphx-glr-example-title

.. _sphx_glr_{1}:

"""

sphinx_gallery_conf = {
    "ignore_pattern": r"__init__\.py",
    "examples_dirs": "./tutorials",
    "gallery_dirs": "./tutorials",
    "show_signature": False,
    "show_memory": False,
    "min_reported_time": float("inf"),
    "filename_pattern": f"{re.escape(os.sep)}run_",
    "default_thumb_file": os.path.join(
        os.path.dirname(__file__), "_static/img/minari-text.png"
    ),
}
```

## Building Theme from source

To contribute to the theme you will need to build it. The toolchain (Python, Node, `uv`, `just`) is pinned in `mise.toml`; install [mise](https://mise.jdx.dev/) and run `mise install` from the repo root to provision matching versions.

```
mise install
just serve
```

`just serve` runs the live-reload docs server bound to `0.0.0.0:8000` so the site is reachable from another device on your LAN (e.g. a phone). To use a different host or port:

```
just serve 127.0.0.1 9000
```

Other recipes in the `Justfile`:

- `just build` — build the docs into `build/docs` once (no live-reload).
- `just lint` — run the pre-commit linters (ruff, prettier, mypy, …).

Each recipe is a thin wrapper around `uvx nox -s <session>`. Nox uses `uv` as its venv backend (configured in `noxfile.py`), so session installs are fast. Available sessions: `docs`, `docs-live`, `lint`, `release`.

For a fuller walkthrough of the contributor workflow — initial setup, linting, the dev server, the release process — see `docs/contributing/workflow.md` (or run `just serve` and browse to it).

## License

This project is licensed under the MIT License.
