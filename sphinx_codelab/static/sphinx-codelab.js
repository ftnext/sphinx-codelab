(() => {
  function headingText(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.nodeValue;
    if (node.nodeType === Node.ELEMENT_NODE && !node.matches(".headerlink")) {
      return [...node.childNodes].map(headingText).join("");
    }
    return "";
  }

  function initialize() {
    const stages = [...document.querySelectorAll(".codelab-stage")];
    if (!stages.length || stages.some(stage => !stage.id)) return;

    const headings = stages.map(stage => stage.querySelector("h2"));
    if (headings.some(heading => !heading)) return;

    let content = stages[0].parentElement;
    while (!stages.every(stage => content.contains(stage))) content = content.parentElement;
    if (content === document.body || !content.parentElement) return;

    const intros = [...content.querySelectorAll(".codelab-intro")];
    const main = content.closest("main, [role='main']") || content;
    const sidebar = document.querySelector(".sphinxsidebar");
    const sidebarSlot = sidebar?.querySelector(".sphinxsidebarwrapper") || sidebar;
    const homeLinks = sidebarSlot?.querySelectorAll(".logo a[href], a.logo[href]") || [];
    const homeBlocks = [...new Set([...homeLinks].map(link => link.closest(".logo")))];
    const homePositions = homeBlocks.map(block => [block, block.parentNode, block.nextSibling]);
    const narrowScreen = window.matchMedia("screen and (max-width: 48rem)");
    const layout = document.createElement("div");
    layout.className = "codelab-layout";
    const navigation = document.createElement("nav");
    navigation.className = "codelab-navigation";
    navigation.setAttribute("aria-label", "ステージ");
    const list = document.createElement("ol");
    const controls = document.createElement("div");
    controls.className = "codelab-controls";
    const position = document.createElement("span");
    position.setAttribute("aria-live", "polite");

    const button = (label, action) => {
      const element = document.createElement("button");
      element.type = "button";
      element.textContent = label;
      element.addEventListener("click", action);
      return element;
    };
    const previous = button("前へ", () => moveTo(current - 1));
    const next = button("次へ", () => moveTo(current + 1));
    const mode = button("全文表示", toggleMode);
    controls.append(previous, position, next);

    const fragments = stages.map(stage => "#" + encodeURIComponent(stage.id));
    const links = headings.map((heading, index) => {
      const link = document.createElement("a");
      link.href = fragments[index];
      link.textContent = (index + 1) + ". " + headingText(heading).trim();
      link.addEventListener("click", event => {
        if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        moveTo(index);
      });
      const item = document.createElement("li");
      item.append(link);
      list.append(item);
      return link;
    });
    navigation.append(list, mode);

    let current = 0;
    let full = false;
    let focusIndex = null;

    function resolveHash() {
      try {
        const id = decodeURIComponent(window.location.hash.slice(1));
        const target = id ? document.getElementById(id) : null;
        return {target, index: target ? stages.findIndex(stage => stage.contains(target)) : -1};
      } catch (error) {
        if (!(error instanceof URIError)) throw error;
        return {target: null, index: -1};
      }
    }

    function render() {
      stages.forEach((stage, index) => {
        const active = !full && index === current;
        stage.classList.toggle("codelab-hidden", !full && !active);
        if (active) links[index].setAttribute("aria-current", "step");
        else links[index].removeAttribute("aria-current");
      });
      intros.forEach(intro => intro.classList.toggle("codelab-hidden", !full && current !== 0));
      position.textContent = (current + 1) + " / " + stages.length;
      previous.disabled = current === 0;
      next.disabled = current === stages.length - 1;
      controls.hidden = full;
      mode.textContent = full ? "ステップ表示" : "全文表示";
    }

    function showHash() {
      const {target, index} = resolveHash();
      if (!full) current = Math.max(index, 0);
      render();
      if (focusIndex !== null && index === focusIndex) {
        const heading = headings[index];
        heading.tabIndex = -1;
        heading.focus({preventScroll: true});
      }
      focusIndex = null;
      if (target) target.scrollIntoView();
    }

    function moveTo(index) {
      focusIndex = index;
      if (window.location.hash === fragments[index]) showHash();
      else window.location.hash = fragments[index];
    }

    function toggleMode() {
      full = !full;
      const {index} = resolveHash();
      if (!full && index !== -1) current = index;
      render();
    }

    function placeNavigation() {
      let slot = layout;
      let stacked = narrowScreen.matches;
      if (sidebar) {
        sidebar.classList.remove("codelab-sidebar-empty");
        const side = sidebar.getBoundingClientRect();
        const body = main.getBoundingClientRect();
        if (!stacked && side.width > 0) {
          if (side.right <= body.left) slot = sidebarSlot;
          else if (side.left < body.right) stacked = true;
        }
        sidebar.classList.toggle("codelab-sidebar-empty", slot === layout);
      }
      layout.classList.toggle("codelab-inline-navigation", slot === layout);
      layout.classList.toggle("codelab-stacked-navigation", stacked);
      if (navigation.parentElement !== slot) {
        const focused = navigation.contains(document.activeElement) ? document.activeElement : null;
        slot.prepend(navigation);
        focused?.focus({preventScroll: true});
      }
    }

    try {
      content.before(layout);
      layout.append(content);
      content.classList.add("codelab-content");
      content.append(controls);
      navigation.prepend(...homeBlocks);
      sidebarSlot?.classList.add("codelab-sidebar-slot");
      placeNavigation();
      showHash();
      window.addEventListener("hashchange", showHash);
      window.addEventListener("resize", placeNavigation);
    } catch (error) {
      [...stages, ...intros].forEach(element => element.classList.remove("codelab-hidden"));
      content.classList.remove("codelab-content");
      controls.remove();
      for (const [block, parent, next] of homePositions.reverse()) {
        parent.insertBefore(block, next);
      }
      navigation.remove();
      sidebarSlot?.classList.remove("codelab-sidebar-slot");
      sidebar?.classList.remove("codelab-sidebar-empty");
      if (layout.contains(content)) layout.before(content);
      layout.remove();
      throw error;
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
  else initialize();
})();
