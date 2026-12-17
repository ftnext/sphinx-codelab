import pytest


@pytest.mark.parametrize(("path", "stages", "intros"), [
    ("index.html", 0, 0),
    ("tutorial.html", 2, 1),
    ("nested/single.html", 1, 1),
    ("search.html", 0, 0),
    ("genindex.html", 0, 0),
])
def test_stage_and_intro_markup(codelab, path, stages, intros):
    html = (codelab / path).read_text(encoding="utf-8")
    assert html.count('class="codelab-stage"') == stages
    assert html.count('class="codelab-intro ') == intros
