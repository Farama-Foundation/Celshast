# Text Formatting

Text formatting is an important aspect of written text. Sphinx provides support for several ways to apply specific formatting.

```{furo-demo}
Content can have inline markup like *emphasis*, **strong emphasis**,
`inline literals`, {sub}`subscript`, {sup}`superscript` and so much more.
Providing a reference to {pep}`8` is straightforward. You can also include
abbreviations like {abbr}`HTML (Hyper Text Markup Language)`.

> This is blockquoted text.

This is a second paragraph in Markdown.

+++

Content can have inline markup like *emphasis*, **strong emphasis**,
``inline literals``, :sub:`subscript`, :sup:`superscript` and so much more.
Providing a reference to :pep:`8` is straightforward. You can also include
abbreviations like :abbr:`HTML (Hyper Text Markup Language)`.

    This is blockquoted text.

This is a second paragraph in reStructuredText.
```

## Horizontal rules

Put a line of hyphens between two paragraphs to separate them. Use `---` in Markdown or `----` in reStructuredText. Leave a blank line on each side.

---

The rule above separates this paragraph from the previous one.
