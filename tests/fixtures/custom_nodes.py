from docutils import nodes
from docutils.parsers.rst import Directive


class HtmlOnlyNode(nodes.General, nodes.Element):
    pass


class OverriddenNode(nodes.General, nodes.Element):
    pass


class CustomNodes(Directive):
    def run(self):
        return [HtmlOnlyNode("", nodes.Text("HTML handler")), OverriddenNode("", nodes.Text("Override"))]


def visit_html(self, node):
    self.body.append(self.starttag(node, "div", suffix="", CLASS="html-handler"))


def visit_codelab(self, node):
    self.body.append(self.starttag(node, "div", suffix="", CLASS="codelab-handler"))


def depart(self, node):
    self.body.append("</div>")


def setup(app):
    app.add_node(HtmlOnlyNode, html=(visit_html, depart))
    app.add_node(OverriddenNode, html=(visit_html, depart), codelab=(visit_codelab, depart))
    app.add_directive("custom-nodes", CustomNodes)
