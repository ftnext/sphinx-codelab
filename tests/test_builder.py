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
