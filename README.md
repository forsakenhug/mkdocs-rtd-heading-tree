# MkDocs RTD Heading Tree

An opt-in sidebar override for the built-in ReadTheDocs theme in MkDocs 1.6.1.
Use it when a page has multiple top-level sections and the sidebar should list
all of them without editing the Markdown or adding a redundant page heading.

Copy [overrides/toc.html](overrides/toc.html) into your existing theme override
directory. Back up any existing toc.html there first. If you do not have an
override directory, create one alongside mkdocs.yml and configure it:

    theme:
      name: readthedocs
      custom_dir: overrides

Rebuild the docs. Page names, collapse behavior, titles-only mode and navigation
depth still belong to the ReadTheDocs theme. Root headings count toward the
depth limit. A real top-level title is shown when present: the override does
not guess whether the first heading is redundant.

Tested on the built-in ReadTheDocs theme in MkDocs 1.6.1. Not a change to MkDocs
itself, Sphinx, Material or the HTML for another theme.

    python -m pip install mkdocs==1.6.1
    python -m unittest -v
