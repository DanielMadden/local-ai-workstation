(() => {
  if (document.documentElement.dataset.openclawLocalModelGuide === "loaded") return;
  document.documentElement.dataset.openclawLocalModelGuide = "loaded";

  const models = [
    {
      id: "qwen3-coder:30b",
      aliases: ["fast-code-tools", "qwen3-coder"],
      name: "Qwen3 Coder 30B",
      badge: "FAST DEFAULT",
      summary: "Best everyday choice for coding, repository work, and browser/tool workflows.",
      strengths: "Fast iteration, code generation, debugging, structured output, tool calling.",
      weaknesses: "Can miss edge cases; weaker than the 120B model for careful final review; text only.",
      facts: "30.5B MoE · Q4_K_M · tools · 262K model context",
      picker: "Fast coding and tools; watch edge cases."
    },
    {
      id: "gpt-oss:120b",
      aliases: ["best-reasoning-review", "gpt-oss"],
      name: "GPT-OSS 120B",
      badge: "STRONGEST TESTED",
      summary: "Use when correctness, deeper reasoning, and careful review matter more than speed.",
      strengths: "Hard reasoning, architecture, critique, code review, edge-case correctness, tool calling.",
      weaknesses: "About 4× slower in the sampled local suite, very memory-heavy, and text only.",
      facts: "116.8B · MXFP4 · tools + thinking · 131K context",
      picker: "Best reasoning and review; slower and heavy."
    },
    {
      id: "qwen2.5vl:latest",
      aliases: ["vision-images-screenshots", "qwen2.5vl"],
      name: "Qwen2.5-VL 8B",
      badge: "VISION",
      summary: "Choose this when the task depends on understanding an image or screenshot.",
      strengths: "Images, screenshots, OCR-like reading, visual layout, and spatial inspection.",
      weaknesses: "No native tool-calling capability in this Ollama build; smaller and weaker for deep code/reasoning; not locally benchmarked here.",
      facts: "8.3B · Q4_K_M · vision · 128K context",
      picker: "Images and screenshots; weaker reasoning, no tools."
    },
    {
      id: "qwen3-embedding:latest",
      aliases: ["qwen3-embedding"],
      name: "Qwen3 Embedding 7.6B",
      badge: "SEARCH ONLY",
      summary: "Retrieval model for semantic search and RAG—not a conversational model.",
      strengths: "Document indexing, semantic search, code/note retrieval, similarity matching.",
      weaknesses: "Cannot replace a chat or agent model and should not appear in the chat-model picker.",
      facts: "7.6B · Q4_K_M · 4096-d embeddings · 40K context",
      picker: "Semantic search only; not a chat model."
    }
  ];

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  const button = element("button", "ocmg-launcher", "Model Guide");
  button.type = "button";
  button.setAttribute("aria-expanded", "false");
  button.setAttribute("aria-controls", "openclaw-local-model-guide");

  const panel = element("section", "ocmg-panel");
  panel.id = "openclaw-local-model-guide";
  panel.hidden = true;
  panel.setAttribute("aria-label", "Local model strengths and weaknesses");

  const header = element("header", "ocmg-header");
  const headingCopy = element("div", "ocmg-heading-copy");
  headingCopy.append(element("div", "ocmg-eyebrow", "YOUR LOCAL MODELS"));
  headingCopy.append(element("h2", "ocmg-title", "Which model should I use?"));
  const close = element("button", "ocmg-close", "×");
  close.type = "button";
  close.setAttribute("aria-label", "Close model guide");
  header.append(headingCopy, close);
  panel.append(header);

  const recommendation = element("div", "ocmg-recommendation");
  recommendation.innerHTML = "<strong>Simple rule:</strong> Qwen Coder for speed, GPT-OSS for maximum care, Qwen VL for images.";
  panel.append(recommendation);

  const cards = element("div", "ocmg-cards");
  for (const model of models) {
    const card = element("article", "ocmg-card");
    const cardHeader = element("div", "ocmg-card-header");
    cardHeader.append(element("h3", "ocmg-card-title", model.name));
    cardHeader.append(element("span", "ocmg-badge", model.badge));
    card.append(cardHeader);
    card.append(element("p", "ocmg-summary", model.summary));

    const details = element("dl", "ocmg-details");
    for (const [label, value] of [
      ["Strengths", model.strengths],
      ["Watch for", model.weaknesses],
      ["Local build", model.facts]
    ]) {
      details.append(element("dt", "", label));
      details.append(element("dd", "", value));
    }
    card.append(details);
    cards.append(card);
  }
  panel.append(cards);

  const evidence = element(
    "p",
    "ocmg-evidence",
    "Local sampled suite: GPT-OSS 8/8 in 39.33s; Qwen Coder 7/8 in 9.41s. Qwen VL was not included."
  );
  panel.append(evidence);

  function setOpen(open) {
    panel.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    if (open) close.focus();
    else button.focus();
  }
  button.addEventListener("click", () => setOpen(panel.hidden));
  close.addEventListener("click", () => setOpen(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) setOpen(false);
  });

  function annotateModelRows() {
    for (const row of document.querySelectorAll("[data-chat-model-option]")) {
      if (row.querySelector(".ocmg-picker-note")) continue;
      const haystack = [
        row.textContent,
        row.getAttribute("data-chat-model-option"),
        row.getAttribute("data-chat-model-key"),
        row.getAttribute("data-chat-model-name")
      ].filter(Boolean).join(" ").toLowerCase();
      const model = models.find((candidate) =>
        [candidate.id, ...candidate.aliases].some((value) => haystack.includes(value))
      );
      if (!model || model.id === "qwen3-embedding:latest") continue;
      const note = element("span", "ocmg-picker-note", model.picker);
      const copy = row.querySelector(".chat-controls__model-option-copy") || row;
      copy.append(note);
    }
  }

  new MutationObserver(annotateModelRows).observe(document.documentElement, {
    childList: true,
    subtree: true
  });
  annotateModelRows();
  document.body.prepend(panel);
  document.body.prepend(button);
})();
