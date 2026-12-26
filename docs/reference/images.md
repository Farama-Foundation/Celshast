# Images

Images can be a great supplement to technical documentation text. Sphinx provides control for their alignment in the content, as well as the ability to add captions.

## Basic Usage

```{furo-demo}
![Documentation preview](../_static/demo.png)

This is from Markdown.

+++

.. image:: ../_static/demo.png

This is from reStructuredText.
```

## Alignment

````{furo-demo}
```{image} ../_static/demo.png
:align: center
```

This is from Markdown.

+++

.. image:: ../_static/demo.png
   :align: center


This is from reStructuredText.
````

## Captions

````{furo-demo}

```{figure} ../_static/demo.png
This is a captioned image, which needs the "figure" directive.
```

This is from Markdown.

+++

.. figure:: ../_static/demo.png

    This is a captioned image, which needs the "figure" directive.

This is from reStructuredText.
````

(light-dark-images)=

## Different images for dark/light mode

Celshast supports [light mode and dark mode](../customisation/colors) colours
out-of-the-box. However, certain images do not work well against certain
backgrounds (eg: if the image has a white background).

You can use the `only-light` and `only-dark` classes, to show different images
based on the currently active colour scheme.

````{furo-demo}

```{image} ../_static/demo-light.png
:align: center
:class: only-light
```

```{image} ../_static/demo-dark.png
:align: center
:class: only-dark
```

```{figure} ../_static/demo-light.png
:align: center
:figclass: only-light
```

```{figure} ../_static/demo-dark.png
:align: center
:figclass: only-dark
```

This is from Markdown.

+++

.. image:: ../_static/demo-light.png
   :align: center
   :class: only-light


.. image:: ../_static/demo-dark.png
   :align: center
   :class: only-dark


.. figure:: ../_static/demo-light.png
   :align: center
   :figclass: only-light


.. figure:: ../_static/demo-dark.png
   :align: center
   :figclass: only-dark


This is from reStructuredText.

````
