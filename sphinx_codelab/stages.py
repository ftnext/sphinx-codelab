from docutils import nodes

from sphinx_codelab.builder import CodelabBuilder


def mark_stages(app, doctree, docname):
    if app.builder.name != CodelabBuilder.name:
        return

    stages = [
        section for section in doctree.findall(nodes.section)
        if isinstance(section.parent, nodes.section)
        and section.parent.parent is doctree
    ]
    for stage in stages:
        if "codelab-stage" not in stage["classes"]:
            stage["classes"].append("codelab-stage")

    if stages:
        mark_intro(stages[0])


def mark_intro(first_stage):
    root = first_stage.parent
    intro = None
    for child in root.children[:root.index(first_stage)]:
        if (
            not isinstance(child, (nodes.Body, nodes.rubric, nodes.sidebar, nodes.topic))
            or isinstance(child, nodes.Invisible)
            or isinstance(child, nodes.topic) and "contents" in child["classes"]
        ):
            intro = None
        elif isinstance(child, nodes.container) and "codelab-intro" in child["classes"]:
            intro = None
        elif intro is None:
            intro = nodes.container(classes=["codelab-intro"])
            root.replace(child, intro)
            intro.append(child)
        else:
            root.remove(child)
            intro.append(child)
