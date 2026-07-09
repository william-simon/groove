const statusText = document.querySelector("[data-status]");
const display = document.getElementById("cheerpj-display");
const currentSectionText = document.querySelector("[data-current-section]");
const sectionList = document.querySelector("[data-section-list]");
const sectionDetail = document.querySelector("[data-section-detail]");
const sectionSearch = document.getElementById("section-search");

let sectionManifest;
let activeSectionId;
let grooveApplication;
let renderSectionList = () => {};

function setStatus(message) {
  statusText.textContent = message;
}

function virtualAppPath(relativePath) {
  const pathname = new URL(relativePath, window.location.href).pathname;
  return `/app${pathname}`;
}

async function loadClasspath() {
  const response = await fetch(new URL("groove-app/classpath.json", window.location.href));
  if (!response.ok) {
    throw new Error(`Could not load classpath metadata: ${response.status}`);
  }

  return response.json();
}

async function loadSections() {
  const response = await fetch(new URL("groove-app/sections/manifest.json", window.location.href));
  if (!response.ok) {
    throw new Error(`Could not load section manifest: ${response.status}`);
  }

  return response.json();
}

function selectedSectionId(manifest) {
  const params = new URLSearchParams(window.location.search);
  const requested = params.get("section");
  if (manifest.sections.some((section) => section.id === requested)) {
    return requested;
  }
  if (manifest.sections.some((section) => section.id === manifest.defaultSection)) {
    return manifest.defaultSection;
  }
  return manifest.sections[0]?.id;
}

function renderSections() {
  const render = () => {
    const query = sectionSearch.value.trim().toLowerCase();
    sectionList.replaceChildren(
      ...sectionManifest.sections
        .filter((section) => matchesSection(section, query))
        .map((section) => sectionButton(section, section.id === activeSectionId)),
    );
  };

  sectionSearch.addEventListener("input", render);
  renderSectionList = render;
  render();
}

function renderSectionDetail(section) {
  sectionDetail.innerHTML = markdownToHtml(section.markdown);
}

function matchesSection(section, query) {
  return (
    query.length === 0 ||
    section.name.toLowerCase().includes(query) ||
    section.id.toLowerCase().includes(query) ||
    section.description.toLowerCase().includes(query)
  );
}

function sectionButton(section, active) {
  const button = document.createElement("button");
  button.className = active ? "sample-item active" : "sample-item";
  button.type = "button";
  button.disabled = active;
  button.innerHTML = `<span>${escapeHtml(section.name)}</span><small>${escapeHtml(section.description)}</small>`;
  button.addEventListener("click", () => {
    selectSection(section.id).catch((error) => {
      console.error(error);
      setStatus(error.message);
    });
  });
  return button;
}

async function selectSection(sectionId, updateHistory = true) {
  const section = sectionManifest.sections.find((entry) => entry.id === sectionId);
  if (!section || section.id === activeSectionId) {
    return;
  }
  if (!grooveApplication) {
    setStatus("GROOVE Simulator is still starting");
    return;
  }

  setActiveSection(section, updateHistory);
  setStatus(`Loading ${section.name}`);
  await grooveApplication.loadGrammar(new URL(section.zip, window.location.href).href);
}

function setActiveSection(section, updateHistory = true) {
  activeSectionId = section.id;
  currentSectionText.textContent = section.name;
  renderSectionList();
  renderSectionDetail(section);

  if (updateHistory) {
    const url = new URL(window.location.href);
    url.searchParams.set("section", section.id);
    window.history.pushState({ section: section.id }, "", url);
  }
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => {
    const escapes = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
    return escapes[char];
  });
}

function markdownToHtml(markdown) {
  const blocks = markdown.trim().split(/\n\s*\n/);
  return blocks.map(markdownBlockToHtml).join("");
}

function markdownBlockToHtml(block) {
  const lines = block.split("\n").map((line) => line.trimEnd());
  const heading = lines[0].match(/^(#{1,3})\s+(.+)$/);
  if (heading) {
    const level = heading[1].length + 1;
    return `<h${level}>${escapeHtml(heading[2].trim())}</h${level}>`;
  }

  if (lines.every((line) => /^[-*]\s+/.test(line.trim()))) {
    const items = lines
      .map((line) => `<li>${escapeHtml(line.trim().replace(/^[-*]\s+/, ""))}</li>`)
      .join("");
    return `<ul>${items}</ul>`;
  }

  const text = lines.map((line) => escapeHtml(line.trim())).join(" ");
  return `<p>${text}</p>`;
}

async function runSimulatorWithClasspath(sectionUrl) {
  const metadata = await loadClasspath();
  const classpath = [
    virtualAppPath("groove-app/bin/Simulator.jar"),
    ...metadata.libJars.map((jar) => virtualAppPath(`groove-app/lib/${jar}`)),
  ].join(":");

  await cheerpjRunMain("nl.utwente.groove.CheerpSimulator", classpath, sectionUrl);
}

async function Java_nl_utwente_groove_CheerpSimulator_nativeSetApplication(lib, application) {
  grooveApplication = application;
  setStatus("GROOVE Simulator ready");
  return new Promise(() => {});
}

async function startGroove() {
  sectionManifest = await loadSections();
  const activeId = selectedSectionId(sectionManifest);
  const activeSection = sectionManifest.sections.find((section) => section.id === activeId);
  const sectionUrl = new URL(activeSection.zip, window.location.href).href;

  currentSectionText.textContent = activeSection.name;
  activeSectionId = activeSection.id;
  renderSections();
  renderSectionDetail(activeSection);

  setStatus("Loading CheerpJ runtime");
  await cheerpjInit({
    version: 17,
    natives: {
      Java_nl_utwente_groove_CheerpSimulator_nativeSetApplication,
    },
  });

  setStatus("Starting GROOVE Simulator");
  cheerpjCreateDisplay(-1, -1, display);

  runSimulatorWithClasspath(sectionUrl).catch((error) => {
    console.error(error);
    setStatus(error.message);
  });
}

window.addEventListener("popstate", () => {
  const sectionId = selectedSectionId(sectionManifest);
  selectSection(sectionId, false).catch((error) => {
    console.error(error);
    setStatus(error.message);
  });
});

window.addEventListener("error", (event) => {
  setStatus(event.message);
});

window.addEventListener("unhandledrejection", (event) => {
  const message = event.reason instanceof Error ? event.reason.message : String(event.reason);
  setStatus(message);
});

startGroove().catch((error) => {
  console.error(error);
  setStatus(error.message);
});
