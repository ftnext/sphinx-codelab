import shutil
import subprocess
import sys
from pathlib import Path

import pytest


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
            output = tmp_path_factory.mktemp(builder)
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-W", "-b", builder, str(source), str(output)],
                capture_output=True,
                encoding="utf-8",
            )
            assert result.returncode == 0, result.stdout + result.stderr
            outputs[builder] = output
        return outputs[builder]

    return run


@pytest.fixture(scope="session")
def codelab(build):
    return build("codelab")
