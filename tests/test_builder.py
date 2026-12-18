import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("builder", ["html", "text"])
def test_other_builders_have_no_codelab_assets_or_markup(build, builder):
    output = build(builder)
    assert not list(output.rglob("sphinx-codelab.js"))
    assert not list(output.rglob("sphinx-codelab.css"))
    for page in output.rglob("*." + builder):
        text = page.read_text(encoding="utf-8")
        assert not any(marker in text for marker in (
            "sphinx-codelab.js", "sphinx-codelab.css", "codelab-stage", "codelab-intro",
        ))


def test_codelab_static_assets_and_paths(codelab):
    tutorial = (codelab / "tutorial.html").read_text(encoding="utf-8")
    nested = (codelab / "nested" / "single.html").read_text(encoding="utf-8")
    for asset in ("sphinx-codelab.js", "sphinx-codelab.css"):
        assert (codelab / "_static" / asset).stat().st_size > 0
        assert f'="_static/{asset}' in tutorial
        assert f'="../_static/{asset}' in nested


@pytest.mark.parametrize("builder", ["html", "dirhtml", "singlehtml", "codelab"])
def test_custom_node_html_handlers(tmp_path, builder):
    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    shutil.copyfile(Path(__file__).parent / "fixtures" / "custom_nodes.py", source / "custom_nodes.py")
    (source / "conf.py").write_text(
        "import sys\nfrom pathlib import Path\n"
        "sys.path.insert(0, str(Path(__file__).parent))\n"
        'extensions = ["sphinx_codelab", "custom_nodes"]\n',
        encoding="utf-8",
    )
    (source / "index.rst").write_text(
        "Custom nodes\n============\n\nStage\n-----\n\n.. custom-nodes::\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", builder, str(source), str(output)],
        capture_output=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    html = (output / "index.html").read_text(encoding="utf-8")
    assert '<div class="html-handler">HTML handler</div>' in html
    handler = "codelab-handler" if builder == "codelab" else "html-handler"
    assert f'<div class="{handler}">Override</div>' in html
