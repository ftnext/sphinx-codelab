from pathlib import Path
from shutil import copyfile
from types import MethodType

from sphinx.builders.html import StandaloneHTMLBuilder


ASSETS = ("sphinx-codelab.css", "sphinx-codelab.js")


class CodelabBuilder(StandaloneHTMLBuilder):
    name = "codelab"
    format = "html"

    def create_translator(self, *args):
        translator = super().create_translator(*args)
        handlers = self.app.registry.translation_handlers
        specific = handlers.get(self.name)
        if specific is not None:
            for name, (visit, depart) in handlers.get(self.format, {}).items():
                if name not in specific:
                    setattr(translator, "visit_" + name, MethodType(visit, translator))
                    if depart:
                        setattr(translator, "depart_" + name, MethodType(depart, translator))
        return translator

    def copy_static_files(self):
        super().copy_static_files()
        static = Path(__file__).parent / "static"
        for name in ASSETS:
            copyfile(static / name, Path(self.outdir) / "_static" / name)


def register_assets(app):
    if app.builder.name == CodelabBuilder.name:
        css, js = ASSETS
        app.add_css_file(css)
        app.add_js_file(js, defer="defer")
