from sphinx_codelab.builder import CodelabBuilder, register_assets
from sphinx_codelab.stages import mark_stages

__version__ = "0.1.0"


def setup(app):
    app.add_builder(CodelabBuilder)
    app.connect("builder-inited", register_assets)
    app.connect("doctree-resolved", mark_stages)
    return {"version": __version__, "parallel_read_safe": True, "parallel_write_safe": True}
