"""Generate the navigation tree from Sphinx's toctree function's output."""

import functools

from bs4 import BeautifulSoup, Tag


def _get_navigation_expand_image(soup: BeautifulSoup) -> Tag:
    retval = soup.new_tag("i", attrs={"class": "icon"})

    svg_element = soup.new_tag("svg")
    svg_use_element = soup.new_tag("use", href="#svg-arrow-right")
    svg_element.append(svg_use_element)

    retval.append(svg_element)
    return retval


# Per-page "current" classes make many trees unique. Bound the number of
# complete input/output HTML pairs retained by long-running Sphinx builds.
@functools.lru_cache(maxsize=32)
def get_navigation_tree(toctree_html: str) -> str:
    """Add controls for nested navigation and mark the current page."""
    if not toctree_html:
        return toctree_html

    soup = BeautifulSoup(toctree_html, "html.parser")

    toctree_checkbox_count = 0
    last_element_with_current = None
    for element in soup.find_all("li", recursive=True):
        # We check all "li" elements, to add a "current-page" to the correct li.
        classes = element.get("class", [])
        if "current" in classes:
            last_element_with_current = element

        # Nothing more to do, unless this has "children"
        if not element.find("ul", recursive=False):
            continue
        link = element.find("a", recursive=False)
        if link is None:
            continue

        # Add a class to indicate that this has children.
        element["class"] = classes + ["has-children"]

        # We're gonna add a checkbox.
        toctree_checkbox_count += 1
        checkbox_name = f"toctree-checkbox-{toctree_checkbox_count}"

        # Add the "label" for the checkbox which will get filled.
        label = soup.new_tag(
            "label",
            attrs={
                "for": checkbox_name,
            },
        )
        screen_reader_label = soup.new_tag(
            "span",
            attrs={"class": "visually-hidden"},
        )
        screen_reader_label.string = f"Toggle navigation of {link.get_text(strip=True)}"
        label.append(screen_reader_label)
        label.append(_get_navigation_expand_image(soup))

        link.insert_after(label)

        # Add the checkbox that's used to store expanded/collapsed state.
        checkbox = soup.new_tag(
            "input",
            attrs={
                "type": "checkbox",
                "class": ["toctree-checkbox"],
                "id": checkbox_name,
                "name": checkbox_name,
                "role": "switch",
            },
        )
        # if this has a "current" class, be expanded by default (by checking the checkbox)
        if "current" in classes:
            checkbox.attrs["checked"] = ""

        label.insert_before(checkbox)

    if last_element_with_current is not None:
        last_element_with_current["class"].append("current-page")
        current = last_element_with_current.find("a", recursive=False)
        if current is not None:
            current["aria-current"] = "page"

    return str(soup)
