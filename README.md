# sphinx-codelab

English | [日本語](https://github.com/ftnext/sphinx-codelab/blob/main/README.ja.md)

sphinx-codelab is a Sphinx extension that builds the same reStructuredText source as either standard HTML or a step-by-step, hands-on tutorial (a Codelab). Switch builders without changing your theme.

## Getting started

Clone this repository and install it in the environment where you build your documentation:

```sh
uv pip install /path/to/sphinx-codelab
```

Add `sphinx_codelab` to your existing `extensions` list in `docs/conf.py`. You don't need to change `html_theme`.

```python
extensions = ["sphinx_codelab"]
```

```sh
uv run sphinx-build -W -b html docs build/html
uv run sphinx-build -W -b codelab docs build/codelab
```

The repository's `docs/` directory contains a ready-to-build example. Open `build/html/index.html` and `build/codelab/index.html` to compare the outputs. In the Codelab, click “次へ” (Next) to go from “準備” (Setup) to “実行” (Run), then use your browser's Back button to return to Setup. The “結果の確認” (Check the result) link on the index page takes you directly to that section.

## Writing Codelabs

- Each document is one Codelab. Sections directly below the document title (normally `h2` in HTML) become stages. The title stays visible, and any introduction before the first section appears with the first stage.
- Subsections, code blocks, and notes stay in their enclosing stage. Pages without stages render as usual. You don't need special directives, labels, or heading markers.
- Stage navigation uses existing Sphinx IDs. Navigate between documents as usual through a `toctree` or cross-references. The Codelab doesn't advance to the next document automatically after the final stage.
- Select “全文表示” (Show full text) to see all stages at once. The full text is also available when printing or when JavaScript is disabled.
- On pages with stages, if your theme has a sidebar to the left of the content (as Alabaster does), the Codelab keeps the project logo or title links to the home page and replaces the other sidebar items with a stage list and a view toggle. If there is no left sidebar, the stage list appears beside the content, or above it on narrow screens. With JavaScript disabled, the original theme sidebar stays unchanged.

## Compatibility and limitations

Tested with Sphinx 8.1.3, Alabaster 1.0.0, and Chromium via Playwright. The Codelab builder relies on Sphinx's standard HTML structure and on scripts and styles being loaded. Compatibility with all themes or with MyST is not guaranteed. Selecting stages from search terms, saving progress, and enabling Codelab on a per-page basis are not supported.

The Codelab builder can render nodes that other extensions register with `app.add_node(..., html=(visit, depart))`. If a node also has a `codelab=` registration, it takes precedence. However, extension code that only runs when `builder.name == "html"` won't run with the Codelab builder. Use `builder.format == "html"` to target HTML builders.

To run the tests, use these commands from the repository root:

```sh
uv sync --extra dev
uv run python -m playwright install chromium
uv run pytest -v
```

On Linux, add `--with-deps` to the Playwright install command if Chromium needs additional system libraries.
