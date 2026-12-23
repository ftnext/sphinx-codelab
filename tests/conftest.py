import shutil
import subprocess
import sys
from pathlib import Path

import pytest


def sphinx_build(builder, source, output):
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", builder, str(source), str(output)],
        capture_output=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return output


@pytest.fixture(scope="session")
def source(tmp_path_factory):
    source = tmp_path_factory.mktemp("source")
    shutil.copytree(Path(__file__).resolve().parents[1] / "docs", source, dirs_exist_ok=True)
    config = source / "conf.py"
    with config.open("a", encoding="utf-8") as file:
        file.write('\nhtml_sidebars = {"nested/single": []}\n')
    index = source / "index.rst"
    original = index.read_text(encoding="utf-8")
    index.write_text(
        original.replace("   tutorial\n", "   tutorial\n   nested/single\n   nested/intro-blocks\n"),
        encoding="utf-8",
    )
    (source / "nested").mkdir()
    (source / "nested" / "single.rst").write_text(
        "Single stage\n============\n\n"
        ".. _single-intro:\n\n"
        "Introduction with a target.\n\n"
        ".. rubric:: Before the first stage\n\n"
        "Only stage\n----------\n\n"
        ".. rubric:: Not a stage\n\n"
        "A footnote reference [#detail]_.\n\n"
        ".. [#detail] Footnote inside the stage.\n",
        encoding="utf-8",
    )
    (source / "nested" / "intro-blocks.rst").write_text(
        "Intro blocks\n============\n\n"
        ".. sidebar:: A leading sidebar\n\n"
        "   Sidebar body.\n\n"
        ".. topic:: A leading topic\n\n"
        "   Topic body.\n\n"
        ".. contents:: On this page\n\n"
        "First step\n----------\n\n"
        "First body.\n\n"
        "Second step\n-----------\n\n"
        "Second body.\n",
        encoding="utf-8",
    )
    return source


@pytest.fixture(scope="session")
def build(source, tmp_path_factory):
    outputs = {}

    def run(builder):
        if builder not in outputs:
            outputs[builder] = sphinx_build(builder, source, tmp_path_factory.mktemp(builder))
        return outputs[builder]

    return run


@pytest.fixture(scope="session")
def codelab(build):
    return build("codelab")


@pytest.fixture(scope="session")
def codelab_with_logo(source, tmp_path_factory):
    root = tmp_path_factory.mktemp("codelab-with-logo")
    branded = root / "source"
    shutil.copytree(source, branded)
    with (branded / "conf.py").open("a", encoding="utf-8") as file:
        file.write(
            '\nhtml_theme_options = {"logo": "logo.svg", "logo_name": True}\n'
            'html_static_path = ["_static"]\n'
        )
    static = branded / "_static"
    static.mkdir()
    (static / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">'
        '<circle cx="20" cy="20" r="20"/></svg>',
        encoding="utf-8",
    )
    return sphinx_build("codelab", branded, root / "output")
