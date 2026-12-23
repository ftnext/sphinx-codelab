import re
from urllib.parse import quote

import pytest
from playwright.sync_api import expect


def tutorial_url(codelab):
    return (codelab / "tutorial.html").as_uri()


def stages(page):
    return page.locator(".codelab-stage")


def navigation(page):
    return page.locator(".codelab-navigation")


def step(page, current, total=2):
    expect(navigation(page).locator('[aria-current="step"]')).to_have_text(
        re.compile(rf"^{current}\. ")
    )
    expect(page.locator(".codelab-controls span")).to_have_text(f"{current} / {total}")
    for index in range(total):
        if index == current - 1:
            expect(stages(page).nth(index)).to_be_visible()
        else:
            expect(stages(page).nth(index)).to_be_hidden()


@pytest.mark.parametrize("name", ["index.html", "search.html", "genindex.html"])
def test_no_ui_without_stages(page, codelab, name):
    page.goto((codelab / name).as_uri())
    expect(navigation(page)).to_have_count(0)
    expect(page.locator(".codelab-controls")).to_have_count(0)
    expect(page.locator(".sphinxsidebarwrapper h3").get_by_text("Navigation")).to_be_visible()


def test_single_stage_and_footnote_target(page, codelab):
    url = (codelab / "nested" / "single.html").as_uri()
    page.goto(url)
    step(page, 1, total=1)
    expect(page.locator(".sphinxsidebar")).to_have_count(0)
    expect(page.locator(".codelab-layout > .codelab-navigation")).to_be_visible()
    expect(page.locator(".codelab-intro")).to_be_visible()
    expect(page.locator(".codelab-intro .rubric")).to_have_text("Before the first stage")
    expect(page.locator("#single-intro")).to_be_attached()
    expect(page.get_by_role("button", name="前へ")).to_be_disabled()
    expect(page.get_by_role("button", name="次へ")).to_be_disabled()
    footnote = stages(page).locator("a.footnote-reference")
    fragment = footnote.get_attribute("href")
    footnote.click()
    expect(page).to_have_url(url + fragment)
    expect(page.locator(fragment)).to_be_in_viewport()


def test_pre_stage_blocks_hide_except_table_of_contents(page, codelab):
    page.goto((codelab / "nested" / "intro-blocks.html").as_uri())
    step(page, 1)
    sidebar = page.get_by_text("A leading sidebar", exact=True)
    topic = page.get_by_text("A leading topic", exact=True)
    contents = page.get_by_text("On this page", exact=True)
    expect(sidebar).to_be_visible()
    expect(topic).to_be_visible()
    expect(contents).to_be_visible()

    page.get_by_role("button", name="次へ").click()
    step(page, 2)
    expect(sidebar).to_be_hidden()
    expect(topic).to_be_hidden()
    expect(contents).to_be_visible()


def test_buttons_history_reload_and_keyboard_stage_list(page, codelab):
    url = tutorial_url(codelab)
    page.goto(url)
    expect(page).to_have_url(url)
    step(page, 1)
    expect(page.locator(".sphinxsidebar .codelab-navigation")).to_be_visible()
    expect(page.locator(".sphinxsidebar .searchformwrapper")).to_be_hidden()
    expect(page.locator(".sphinxsidebar h3").get_by_text("Navigation")).to_be_hidden()
    expect(page.locator(".codelab-layout > .codelab-navigation")).to_have_count(0)
    expect(page.locator(".codelab-content h1")).to_be_visible()
    expect(page.locator(".codelab-intro")).to_be_visible()
    assert page.evaluate("document.activeElement === document.body")

    links = navigation(page).locator("ol").get_by_role("link")
    expect(links).to_have_text(["1. 準備", "2. 実行"])
    first_id = stages(page).first.get_attribute("id")
    first_hash = "#" + quote(first_id, safe="")
    expect(links.first).to_have_attribute("href", first_hash)
    previous = page.get_by_role("button", name="前へ")
    next_button = page.get_by_role("button", name="次へ")
    expect(previous).to_be_disabled()
    next_button.click()
    step(page, 2)
    expect(page).to_have_url(url + "#run-python")
    expect(stages(page).nth(1).locator("h2")).to_be_focused()
    expect(page.locator(".codelab-content h1")).to_be_visible()
    expect(page.locator(".codelab-intro")).to_be_hidden()
    expect(next_button).to_be_disabled()

    page.go_back()
    step(page, 1)
    expect(page).to_have_url(url)
    page.go_forward()
    step(page, 2)
    expect(page).to_have_url(url + "#run-python")
    page.reload()
    step(page, 2)
    previous.click()
    step(page, 1)
    expect(page).to_have_url(url + first_hash)

    links.nth(1).focus()
    page.keyboard.press("Enter")
    step(page, 2)
    expect(stages(page).nth(1).locator("h2")).to_be_focused()
    expect(stages(page).nth(1).locator("h2")).to_have_css("outline-style", "solid")
    links.first.click()
    expect(page).to_have_url(url + first_hash)
    step(page, 1)


def test_references_and_back_to_title(page, codelab):
    url = tutorial_url(codelab)
    page.goto(url)
    stages(page).first.get_by_role("link", name="結果の確認").click()
    expect(page).to_have_url(url + "#check-result")
    step(page, 2)
    expect(page.locator("#check-result h3")).to_be_in_viewport()

    alias = stages(page).nth(1).locator("span[id]").first.get_attribute("id")
    page.evaluate("(id) => { window.location.hash = encodeURIComponent(id); }", alias)
    expect(page).to_have_url(url + "#" + quote(alias, safe=""))
    step(page, 2)
    title = page.locator(".codelab-content h1")
    title.locator(".headerlink").evaluate("(link) => link.click()")
    step(page, 1)
    expect(title).to_be_in_viewport()
    expect(page.locator(".codelab-intro")).to_be_visible()

    page.goto((codelab / "index.html").as_uri())
    page.get_by_role("link", name="結果の確認").click()
    expect(page).to_have_url(url + "#check-result")
    step(page, 2)
    expect(page.locator("#check-result h3")).to_be_in_viewport()


@pytest.mark.parametrize("fragment", ["#missing", "#%E0%A4%A"])
def test_invalid_hash_falls_back_without_error(page, codelab, fragment):
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    url = tutorial_url(codelab) + fragment
    page.goto(url)
    step(page, 1)
    expect(page).to_have_url(url)
    assert not errors


def test_full_view_preserves_history_and_uses_hash_on_return(page, codelab):
    url = tutorial_url(codelab) + "#run-python"
    page.goto(url)
    before = page.evaluate("window.history.length")
    full = page.get_by_role("button", name="全文表示")
    stepped = page.get_by_role("button", name="ステップ表示")
    step(page, 2)
    full.click()
    expect(page).to_have_url(url)
    assert page.evaluate("window.history.length") == before
    expect(page.locator(".codelab-intro")).to_be_visible()
    expect(stages(page).first).to_be_visible()
    expect(stages(page).nth(1)).to_be_visible()
    expect(page.get_by_role("button", name="次へ")).to_be_hidden()
    page.locator(".codelab-content h1 .headerlink").evaluate("(link) => link.click()")
    expect(page).to_have_url(re.compile(r"#python-hands-on$"))
    expect(stages(page).nth(1)).to_be_visible()
    stepped.click()
    step(page, 2)
    full.click()
    first = navigation(page).locator("ol").get_by_role("link").first
    first.click()
    expect(page).to_have_url(tutorial_url(codelab) + first.get_attribute("href"))
    expect(stages(page).nth(1)).to_be_visible()
    expect(stages(page).first.locator("h2")).to_be_in_viewport()
    stepped.click()
    step(page, 1)


@pytest.mark.parametrize("width", [1280, 390])
def test_replaced_sidebar_keeps_home_link(page, codelab, width):
    page.set_viewport_size({"width": width, "height": 844})
    page.goto(tutorial_url(codelab))
    nav = navigation(page)
    home = nav.get_by_role("link", name="sphinx-codelab")
    expect(home).to_be_visible()
    assert home.bounding_box()["y"] < nav.locator("ol").bounding_box()["y"]
    home.click()
    expect(page).to_have_url((codelab / "index.html").as_uri())


def test_replaced_sidebar_keeps_image_and_project_name_links(page, codelab_with_logo):
    page.goto(tutorial_url(codelab_with_logo))
    nav = navigation(page)
    stage_list = nav.locator("ol")
    for label in ("Logo", "sphinx-codelab"):
        link = nav.get_by_role("link", name=label, exact=True)
        expect(link).to_be_visible()
        expect(link).to_have_attribute("href", "index.html")
        assert link.bounding_box()["y"] < stage_list.bounding_box()["y"]


def test_print_and_narrow_layout(page, codelab):
    page.goto(tutorial_url(codelab) + "#run-python")
    step(page, 2)
    expect(page.locator(".sphinxsidebar .codelab-navigation")).to_be_visible()
    for width in (850, 390):
        page.set_viewport_size({"width": width, "height": 844})
        expect(page.locator(".codelab-layout > .codelab-navigation")).to_be_visible()
        expect(page.locator(".sphinxsidebar")).to_be_hidden()
        nav = navigation(page).bounding_box()
        body = page.locator(".codelab-content").bounding_box()
        assert nav["y"] + nav["height"] <= body["y"]
        assert nav["x"] + nav["width"] <= width
        assert body["x"] + body["width"] <= width
    page.set_viewport_size({"width": 1280, "height": 844})
    expect(page.locator(".sphinxsidebar .codelab-navigation")).to_be_visible()
    page.emulate_media(media="print")
    expect(navigation(page)).to_be_hidden()
    expect(page.locator(".codelab-controls")).to_be_hidden()
    expect(page.locator(".codelab-intro")).to_be_visible()
    expect(stages(page).first).to_be_visible()
    expect(stages(page).nth(1)).to_be_visible()


def test_no_javascript(browser, codelab):
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(tutorial_url(codelab))
        expect(navigation(page)).to_have_count(0)
        expect(page.locator(".sphinxsidebar h3").get_by_text("Navigation")).to_be_visible()
        expect(page.locator(".codelab-intro")).to_be_visible()
        expect(stages(page).first).to_be_visible()
        expect(stages(page).nth(1)).to_be_visible()
        stages(page).first.get_by_role("link", name="結果の確認").click()
        expect(page.locator("#check-result h3")).to_be_in_viewport()
    finally:
        context.close()


def test_failed_initialization_restores_readability(page, codelab):
    page.add_init_script("Element.prototype.scrollIntoView = () => { throw Error('test'); };")
    page.goto(tutorial_url(codelab) + "#run-python")
    expect(navigation(page)).to_have_count(0)
    expect(page.locator(".sphinxsidebar .searchformwrapper")).to_be_visible()
    expect(page.locator(".sphinxsidebar .logo a")).to_be_visible()
    expect(page.locator(".codelab-intro")).to_be_visible()
    expect(stages(page).first).to_be_visible()
    expect(stages(page).nth(1)).to_be_visible()
