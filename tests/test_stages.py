import pytest
from docutils import nodes

from sphinx_codelab.stages import mark_intro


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


def test_intro_groups_sidebar_and_topic_but_not_contents():
    sidebar = nodes.sidebar()
    topic = nodes.topic()
    contents = nodes.topic(classes=["contents"])
    stage = nodes.section()
    root = nodes.section("", sidebar, topic, contents, stage)

    mark_intro(stage)

    intro = root[0]
    assert intro["classes"] == ["codelab-intro"]
    assert intro.children == [sidebar, topic]
    assert contents.parent is root
