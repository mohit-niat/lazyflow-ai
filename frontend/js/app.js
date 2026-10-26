/**
 * LazyFlow AI — Application Controller
 * High-performance, modern UI controller managing:
 * - Dashboard Spotlight & Visual Telemetry
 * - File Organizer with Category Triage
 * - PDF Intelligence & Split Chat with PDF
 * - Task Board & Meeting Notes Intelligence
 * - Smart Renamer & Semantic Local File Search
 * - Automation Rules & Operation History Analytics
 * - Theme Engine & Keyboard Accessibility
 */

// Global State
let currentOrganizerPreview = null;
let currentRenamerSuggestions = [];
let currentPdfPath = null;
let currentTasks = [];
let chatHistory = [];
let pdfChatHistory = [];
let totalOrganizedCount = 0;
let currentMeetingData = null;

const DEFAULT_SAMPLE_FOLDER = "C:\\lazyflow-ai\\sample_data\\sample_messy_folder";
const DEFAULT_SAMPLE_PDF = "C:\\lazyflow-ai\\sample_data\\sample_project_roadmap.pdf";
const DEFAULT_SAMPLE_NOTES = `Subject: Sprint Planning & Product Launch Notes

1. David needs to deploy the FastAPI server and verify CORS settings by tomorrow at 3:00 PM. (Priority: High)
2. Maria will prepare the slide deck for the open-source judges by Friday EOD. (Priority: High)
3. James needs to clean up the README documentation and add installation instructions before Sunday night. (Priority: Medium)
4. We need to test the file renamer with 50+ mixed files to ensure zero collisions before launch day.
5. Budget review with stakeholders is scheduled for next Tuesday at 11:00 AM.`;

// ----------------------------------------------------
// App Bootstrap
// ----------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
  initIcons();
  initTheme();
  initSidebar();
  setupNavigation();
  checkBackendHealth();
  loadDashboardStats();
  setupOrganizer();
  setupPDFSummarizer();
  setupChatWithPDF();
  setupTaskExtractor();
  setupMeetingNotes();
  setupSmartRenamer();
  setupSearch();
  setupRules();
  setupAnalytics();
  setupChat();
  setupKeyboardShortcuts();
});

function initIcons() {
  if (window.feather) {
    feather.replace();
  }
}

// ----------------------------------------------------
// Theme Management (Dark / Light)
// ----------------------------------------------------
function initTheme() {
  const saved = localStorage.getItem("lazyflow_theme") || "dark";
  setTheme(saved);

  const toggleBtn = document.getElementById("btn-theme-toggle");
  if (toggleBtn) {
    toggleBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      const next = current === "dark" ? "light" : "dark";
      setTheme(next);
      showToast("Theme Updated", `Switched to ${next} theme`, "info");
    });
  }

  const settingsBtn = document.getElementById("btn-settings-theme");
  if (settingsBtn) {
    settingsBtn.addEventListener("click", () => {
      if (toggleBtn) toggleBtn.click();
    });
  }
}

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("lazyflow_theme", theme);

  const icon = document.getElementById("theme-icon");
  if (icon) {
    icon.setAttribute("data-feather", theme === "dark" ? "sun" : "moon");
    initIcons();
  }
}

// ----------------------------------------------------
// Sidebar Collapse & Mobile Drawer
// ----------------------------------------------------
function initSidebar() {
  const sidebar = document.getElementById("app-sidebar");
  const toggleBtn = document.getElementById("btn-sidebar-toggle");

  const isCollapsed = localStorage.getItem("lazyflow_sidebar_collapsed") === "true";
  if (isCollapsed && window.innerWidth > 768) {
    sidebar.classList.add("collapsed");
  }

  if (toggleBtn) {
    toggleBtn.addEventListener("click", () => {
      if (window.innerWidth <= 768) {
        sidebar.classList.toggle("mobile-open");
      } else {
        sidebar.classList.toggle("collapsed");
        localStorage.setItem("lazyflow_sidebar_collapsed", sidebar.classList.contains("collapsed"));
      }
      initIcons();
    });
  }
}

// ----------------------------------------------------
// Toast Notifications
// ----------------------------------------------------
function showToast(title, message, type = "info", duration = 3500) {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;

  let iconName = "info";
  if (type === "success") iconName = "check-circle";
  if (type === "error") iconName = "alert-triangle";
  if (type === "warning") iconName = "alert-circle";

  toast.innerHTML = `
    <i data-feather="${iconName}" style="flex-shrink:0; width:16px; height:16px;"></i>
    <div style="flex:1;">
      <div style="font-weight:600; font-size:0.84rem;">${title}</div>
      <div style="font-size:0.78rem; color:var(--text-secondary); margin-top:1px;">${message}</div>
    </div>
    <button style="background:transparent; border:none; color:var(--text-muted); cursor:pointer;" onclick="this.parentElement.remove()">✕</button>
  `;

  container.appendChild(toast);
  initIcons();

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(6px)";
    setTimeout(() => toast.remove(), 200);
  }, duration);
}

// ----------------------------------------------------
// Navigation & Tab Switching
// ----------------------------------------------------
function setupNavigation() {
  const links = document.querySelectorAll(".nav-link[data-tab]");
  links.forEach((link) => {
    link.addEventListener("click", () => {
      const tabId = link.getAttribute("data-tab");
      switchTab(tabId);
    });
  });

  const brandLink = document.getElementById("brand-link");
  if (brandLink) {
    brandLink.addEventListener("click", (e) => {
      e.preventDefault();
      switchTab("tab-dashboard");
    });
  }

  // Dashboard spotlight quick prompt handler
  const dashInput = document.getElementById("dash-quick-input");
  const dashRun = document.getElementById("btn-dash-quick-run");

  function runDashCommand() {
    const val = (dashInput.value || "").toLowerCase().trim();
    if (!val) return;

    if (val.includes("organize") || val.includes("file") || val.includes("folder") || val.includes("download")) {
      switchTab("tab-organizer");
      document.getElementById("btn-load-sample-folder").click();
    } else if (val.includes("pdf") || val.includes("summarize") || val.includes("roadmap")) {
      switchTab("tab-pdf");
      document.getElementById("btn-load-sample-pdf").click();
    } else if (val.includes("task") || val.includes("deadline") || val.includes("notes")) {
      switchTab("tab-tasks");
      document.getElementById("btn-load-sample-notes").click();
    } else if (val.includes("rename") || val.includes("clean") || val.includes("name")) {
      switchTab("tab-renamer");
      document.getElementById("btn-renamer-sample-folder").click();
    } else if (val.includes("search")) {
      switchTab("tab-search");
    } else {
      switchTab("tab-chat");
      setChatPrompt(dashInput.value);
    }
  }

  if (dashRun) dashRun.addEventListener("click", runDashCommand);
  if (dashInput) {
    dashInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") runDashCommand();
    });
  }
}

function switchTab(tabId) {
  const links = document.querySelectorAll(".nav-link[data-tab]");
  links.forEach((l) => {
    l.classList.toggle("active", l.getAttribute("data-tab") === tabId);
  });

  document.querySelectorAll(".tab-pane").forEach((pane) => {
    pane.classList.remove("active");
  });

  const target = document.getElementById(tabId);
  if (target) {
    target.classList.add("active");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  if (tabId === "tab-analytics") {
    loadAnalytics();
  }
  if (tabId === "tab-rules") {
    loadRules();
  }

  initIcons();
}

function fillDashPrompt(text) {
  const input = document.getElementById("dash-quick-input");
  if (input) {
    input.value = text;
    document.getElementById("btn-dash-quick-run").click();
  }
}

// ----------------------------------------------------
// Health Check & Ollama Detection
// ----------------------------------------------------
async function checkBackendHealth() {
  const dot = document.getElementById("ollama-status-dot");
  const text = document.getElementById("ollama-telemetry-text");
  const modelSelect = document.getElementById("model-selector");
  const settingsModel = document.getElementById("settings-active-model");
  const dashEngine = document.getElementById("dash-engine-val");

  try {
    const res = await fetch("/api/health");
    if (!res.ok) throw new Error("Health check failed");
    const data = await res.json();

    if (data.ollama_connected) {
      dot.className = "status-dot online";
      text.textContent = "Ollama: Connected (GPU)";

      if (data.models_available && data.models_available.length > 0) {
        modelSelect.innerHTML = "";
        data.models_available.forEach((name) => {
          const opt = document.createElement("option");
          opt.value = name;
          opt.textContent = name.includes("1b") ? `${name} (Fast, GPU)` : name;
          if (name === data.default_model) opt.selected = true;
          modelSelect.appendChild(opt);
        });
      }

      const activeName = getSelectedModel();
      if (dashEngine) dashEngine.textContent = activeName;
      if (settingsModel) settingsModel.textContent = activeName;
    } else {
      dot.className = "status-dot";
      text.textContent = "Ollama: Offline";
      showToast("Ollama Offline", "Start Ollama with `ollama serve` to enable local AI.", "warning");
    }
  } catch (err) {
    dot.className = "status-dot";
    text.textContent = "Backend: Offline";
  }
}

function getSelectedModel() {
  const sel = document.getElementById("model-selector");
  return sel ? sel.value : "gemma3:1b";
}

// ----------------------------------------------------
// Dashboard Telemetry & Activity Stream
// ----------------------------------------------------
async function loadDashboardStats() {
  try {
    const res = await fetch("/api/dashboard/stats");
    if (!res.ok) return;
    const data = await res.json();

    const timeline = document.getElementById("dashboard-activity-timeline");
    if (timeline && data.recent_activities && data.recent_activities.length > 0) {
      timeline.innerHTML = "";
      data.recent_activities.slice().reverse().forEach((act) => {
        const node = document.createElement("div");
        node.className = "timeline-node";
        node.innerHTML = `
          <div class="node-bullet ${act.type || 'system'}"></div>
          <div class="node-content">
            <div class="node-title">${act.action}</div>
            <div class="node-desc">${act.detail}</div>
            <div class="node-time">${act.timestamp || 'Recent'}</div>
          </div>
        `;
        timeline.appendChild(node);
      });
    }

    const filesVal = document.getElementById("dash-files-val");
    if (filesVal) filesVal.textContent = totalOrganizedCount;

    const tasksVal = document.getElementById("dash-tasks-val");
    if (tasksVal) tasksVal.textContent = currentTasks.length;
  } catch (err) {
    console.warn("Dashboard stats error:", err);
  }
}

// ----------------------------------------------------
// TAB 1: File Triage & Organizer
// ----------------------------------------------------
function setupOrganizer() {
  const pathInput = document.getElementById("organizer-path-input");
  const btnSample = document.getElementById("btn-load-sample-folder");
  const btnScan = document.getElementById("btn-scan-folder");
  const btnPreview = document.getElementById("btn-preview-organize");
  const btnOpenModal = document.getElementById("btn-open-organize-modal");
  const btnConfirmApply = document.getElementById("btn-confirm-organize-apply");

  const skeleton = document.getElementById("organizer-skeleton");
  const emptyState = document.getElementById("organizer-empty-state");
  const previewContainer = document.getElementById("organizer-preview-container");

  btnSample.addEventListener("click", () => {
    pathInput.value = DEFAULT_SAMPLE_FOLDER;
  });

  btnScan.addEventListener("click", async () => {
    const path = pathInput.value.trim();
    if (!path) {
      showToast("Path Required", "Please specify a folder path to scan.", "warning");
      return;
    }

    if (emptyState) emptyState.style.display = "none";
    if (skeleton) skeleton.style.display = "block";
    btnScan.disabled = true;

    try {
      const res = await fetch("/api/organizer/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder_path: path }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      renderOrganizerCategories(data);
      showToast("Scan Finished", `Found ${data.total_files} files (${data.total_size_formatted})`, "success");
    } catch (err) {
      showToast("Scan Error", err.message, "error");
    } finally {
      if (skeleton) skeleton.style.display = "none";
      btnScan.disabled = false;
    }
  });

  btnPreview.addEventListener("click", async () => {
    const path = pathInput.value.trim();
    if (!path) {
      showToast("Path Required", "Please specify a folder path to preview.", "warning");
      return;
    }

    if (emptyState) emptyState.style.display = "none";
    if (skeleton) skeleton.style.display = "block";
    btnPreview.disabled = true;

    try {
      const res = await fetch("/api/organizer/preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder_path: path, structure_type: "by_category" }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      currentOrganizerPreview = data;
      renderOrganizerPreviewTable(data);
      showToast("Preview Simulated", `${data.moves_planned} movements proposed safely.`, "info");
    } catch (err) {
      showToast("Preview Error", err.message, "error");
    } finally {
      if (skeleton) skeleton.style.display = "none";
      btnPreview.disabled = false;
    }
  });

  btnOpenModal.addEventListener("click", () => {
    if (!currentOrganizerPreview) return;
    document.getElementById("modal-move-count").textContent = currentOrganizerPreview.moves_planned;
    document.getElementById("modal-folder-path").textContent = currentOrganizerPreview.folder_path;
    openModal("organize-modal");
  });

  btnConfirmApply.addEventListener("click", async () => {
    if (!currentOrganizerPreview) return;
    closeModal("organize-modal");

    btnOpenModal.disabled = true;
    btnOpenModal.textContent = "Executing Moves...";

    try {
      const res = await fetch("/api/organizer/apply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          folder_path: currentOrganizerPreview.folder_path,
          approved_actions: currentOrganizerPreview.preview_actions,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      totalOrganizedCount += data.moved_count || 0;
      showToast("Files Organized", `Moved ${data.moved_count} files safely.`, "success");
      loadDashboardStats();

      // Show audit
      renderOrganizerAudit(data);
      btnPreview.click();
    } catch (err) {
      showToast("Move Error", err.message, "error");
    } finally {
      btnOpenModal.disabled = false;
      btnOpenModal.textContent = "Approve & Execute";
      initIcons();
    }
  });
}

function renderOrganizerCategories(data) {
  const catList = document.getElementById("organizer-cat-list");
  if (!catList) return;
  catList.innerHTML = `<div class="cat-filter-btn active"><span>All Files</span><span>${data.total_files}</span></div>`;

  for (const [cat, count] of Object.entries(data.categories || {})) {
    const item = document.createElement("div");
    item.className = "cat-filter-btn";
    item.innerHTML = `<span>${cat}</span><span>${count}</span>`;
    item.addEventListener("click", () => {
      document.querySelectorAll(".cat-filter-btn").forEach((b) => b.classList.remove("active"));
      item.classList.add("active");
      filterOrganizerTable(cat);
    });
    catList.appendChild(item);
  }
}

function filterOrganizerTable(category) {
  const rows = document.querySelectorAll("#organizer-preview-tbody tr");
  rows.forEach((row) => {
    const cat = row.getAttribute("data-category");
    if (category === "All Files" || cat === category) {
      row.style.display = "";
    } else {
      row.style.display = "none";
    }
  });
}

function renderOrganizerPreviewTable(data) {
  const container = document.getElementById("organizer-preview-container");
  const tbody = document.getElementById("organizer-preview-tbody");
  const modalBtn = document.getElementById("btn-open-organize-modal");
  const movesCount = document.getElementById("preview-moves-count");

  tbody.innerHTML = "";
  if (movesCount) movesCount.textContent = data.moves_planned;
  if (modalBtn) modalBtn.style.display = data.moves_planned > 0 ? "inline-flex" : "none";

  data.preview_actions.forEach((act) => {
    const tr = document.createElement("tr");
    tr.setAttribute("data-category", act.category);

    let statusBadge = '<span class="badge priority-low">Ready to Move</span>';
    if (act.already_organized) {
      statusBadge = '<span class="badge badge-other">In Place</span>';
    } else if (act.has_conflict) {
      statusBadge = `<span class="badge priority-medium">${act.conflict_resolution}</span>`;
    }

    tr.innerHTML = `
      <td style="font-weight:600;">${act.file_name}</td>
      <td><span class="badge badge-doc">${act.category}</span></td>
      <td style="font-family:var(--font-mono); font-size:0.75rem; color:var(--text-muted);">${act.current_path}</td>
      <td style="font-family:var(--font-mono); font-size:0.75rem; color:var(--accent-cyan);">${act.proposed_path}</td>
      <td>${statusBadge}</td>
    `;
    tbody.appendChild(tr);
  });

  container.style.display = "block";
  initIcons();
}

function renderOrganizerAudit(data) {
  const container = document.getElementById("organizer-audit-container");
  const list = document.getElementById("organizer-audit-list");
  list.innerHTML = "";

  if (data.audit_trail && data.audit_trail.length > 0) {
    data.audit_trail.forEach((a) => {
      const d = document.createElement("div");
      d.innerHTML = `✓ <strong>${a.file_name}</strong> moved to <em>${a.new_location}</em>`;
      list.appendChild(d);
    });
  } else {
    list.innerHTML = "<div>All files were already in correct category subfolders.</div>";
  }
  container.style.display = "block";
}

// ----------------------------------------------------
// TAB 2: PDF Document Intelligence
// ----------------------------------------------------
function setupPDFSummarizer() {
  const dropzone = document.getElementById("pdf-dropzone");
  const fileInput = document.getElementById("pdf-file-input");
  const sampleBtn = document.getElementById("btn-load-sample-pdf");
  const statusBox = document.getElementById("pdf-selected-status");
  const statusName = document.getElementById("pdf-selected-name");
  const btnSummarize = document.getElementById("btn-summarize-pdf");
  const btnLabel = document.getElementById("pdf-btn-label");

  const skeleton = document.getElementById("pdf-skeleton");
  const emptyState = document.getElementById("pdf-empty-state");
  const resultPanel = document.getElementById("pdf-result-panel");
  const copyBtn = document.getElementById("btn-copy-pdf-summary");

  let selectedFileObj = null;
  let selectedLocalPath = null;

  sampleBtn.addEventListener("click", () => {
    selectedFileObj = null;
    selectedLocalPath = DEFAULT_SAMPLE_PDF;
    statusName.textContent = "sample_project_roadmap.pdf (Preloaded Sample)";
    statusBox.style.display = "flex";
    if (emptyState) emptyState.style.display = "none";
    initIcons();
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      selectedFileObj = e.target.files[0];
      selectedLocalPath = null;
      statusName.textContent = `${selectedFileObj.name} (${(selectedFileObj.size / 1024).toFixed(1)} KB)`;
      statusBox.style.display = "flex";
      if (emptyState) emptyState.style.display = "none";
      initIcons();
    }
  });

  btnSummarize.addEventListener("click", async () => {
    if (!selectedFileObj && !selectedLocalPath) return;

    btnSummarize.disabled = true;
    btnLabel.textContent = "Reading & Summarizing...";
    if (skeleton) skeleton.style.display = "block";
    if (emptyState) emptyState.style.display = "none";
    if (resultPanel) resultPanel.style.display = "none";

    try {
      let data = null;
      const model = getSelectedModel();

      if (selectedFileObj) {
        const formData = new FormData();
        formData.append("file", selectedFileObj);
        formData.append("model", model);
        const res = await fetch("/api/pdf/upload-and-summarize", { method: "POST", body: formData });
        data = await res.json();
        if (!res.ok) throw new Error(data.detail || data.error);
      } else {
        const formData = new FormData();
        formData.append("pdf_path", selectedLocalPath);
        formData.append("model", model);
        const res = await fetch("/api/pdf/summarize-path", { method: "POST", body: formData });
        data = await res.json();
        if (!res.ok) throw new Error(data.detail || data.error);
      }

      currentPdfPath = data.saved_temp_path;
      renderPDFSummary(data);
      if (copyBtn) copyBtn.style.display = "inline-flex";

      showToast("PDF Summarized", `Synthesized ${data.file_name}`, "success");
      loadDashboardStats();
    } catch (err) {
      showToast("PDF Error", err.message, "error");
    } finally {
      if (skeleton) skeleton.style.display = "none";
      btnSummarize.disabled = false;
      btnLabel.textContent = "Generate AI Summary";
    }
  });

  if (copyBtn) {
    copyBtn.addEventListener("click", () => {
      const text = document.getElementById("pdf-summary-markdown").getAttribute("data-raw") || "";
      navigator.clipboard.writeText(text).then(() => {
        showToast("Copied", "Summary copied as Markdown.", "success");
      });
    });
  }
}

function renderPDFSummary(data) {
  const panel = document.getElementById("pdf-result-panel");
  const meta = document.getElementById("pdf-meta-info");
  const markdown = document.getElementById("pdf-summary-markdown");

  meta.textContent = `DOCUMENT: ${data.file_name} • PAGES: ${data.total_pages} • INFERENCE: ${data.model_used} (100% On-Device)`;
  markdown.setAttribute("data-raw", data.summary);
  markdown.innerHTML = marked.parse(data.summary);

  panel.style.display = "block";

  // Also update Context Snippets in the Chat with PDF tab!
  const snippets = document.getElementById("pdf-context-snippets");
  if (snippets) {
    snippets.innerHTML = `
      <div class="passage-card">
        <div class="passage-page-tag">Document Context • ${data.file_name}</div>
        <div style="color:var(--text-secondary); font-size:0.78rem;">Loaded ${data.total_pages} pages. Local passage retrieval is active.</div>
      </div>
    `;
  }
}

// ----------------------------------------------------
// TAB 3: Interactive Chat With PDF
// ----------------------------------------------------
function setupChatWithPDF() {
  const input = document.getElementById("pdf-qa-input");
  const sendBtn = document.getElementById("btn-ask-pdf");
  const history = document.getElementById("pdf-chat-history");

  async function askPdf() {
    const q = input.value.trim();
    if (!q) return;

    if (!currentPdfPath) {
      currentPdfPath = DEFAULT_SAMPLE_PDF;
    }

    appendPdfBubble("user", q);
    input.value = "";

    const loadingBubble = appendPdfBubble("assistant", "Retrieving document passages with Gemma 3...");

    try {
      const res = await fetch("/api/pdf/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pdf_path: currentPdfPath,
          question: q,
          model: getSelectedModel(),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      loadingBubble.innerHTML = marked.parse(data.answer);

      // Add to passages list
      const snippets = document.getElementById("pdf-context-snippets");
      if (snippets) {
        const pCard = document.createElement("div");
        pCard.className = "passage-card";
        pCard.innerHTML = `
          <div class="passage-page-tag">Query Context</div>
          <div style="font-weight:600; font-size:0.78rem; margin-bottom:2px;">"${q}"</div>
          <div style="color:var(--text-secondary); font-size:0.74rem;">Answered locally with ${data.model_used}.</div>
        `;
        snippets.appendChild(pCard);
      }
    } catch (err) {
      loadingBubble.textContent = "Error: " + err.message;
      showToast("Q&A Error", err.message, "error");
    }
  }

  if (sendBtn) sendBtn.addEventListener("click", askPdf);
  if (input) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") askPdf();
    });
  }
}

function setPdfQuestion(text) {
  const input = document.getElementById("pdf-qa-input");
  if (input) {
    input.value = text;
    document.getElementById("btn-ask-pdf").click();
  }
}

function appendPdfBubble(role, content) {
  const box = document.getElementById("pdf-chat-history");
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${role}`;
  bubble.textContent = content;
  box.appendChild(bubble);
  box.scrollTop = box.scrollHeight;
  return bubble;
}

// ----------------------------------------------------
// TAB 4: AI Task & Deadline Board
// ----------------------------------------------------
function setupTaskExtractor() {
  const textInput = document.getElementById("task-text-input");
  const btnSample = document.getElementById("btn-load-sample-notes");
  const btnExtract = document.getElementById("btn-extract-tasks");
  const btnLabel = document.getElementById("tasks-btn-label");

  const searchInput = document.getElementById("task-search-input");
  const filterSelect = document.getElementById("task-filter-select");

  btnSample.addEventListener("click", () => {
    textInput.value = DEFAULT_SAMPLE_NOTES;
  });

  btnExtract.addEventListener("click", async () => {
    const text = textInput.value.trim();
    if (!text) {
      showToast("Text Required", "Please enter or paste notes first.", "warning");
      return;
    }

    btnExtract.disabled = true;
    btnLabel.textContent = "Extracting with Gemma 3...";

    try {
      const res = await fetch("/api/tasks/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text, model: getSelectedModel() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      currentTasks = data.tasks || [];
      renderTaskBoard();
      showToast("Tasks Extracted", `Parsed ${currentTasks.length} action items.`, "success");
      loadDashboardStats();
    } catch (err) {
      showToast("Task Error", err.message, "error");
    } finally {
      btnExtract.disabled = false;
      btnLabel.textContent = "Extract Tasks";
    }
  });

  if (searchInput) searchInput.addEventListener("input", renderTaskBoard);
  if (filterSelect) filterSelect.addEventListener("change", renderTaskBoard);

  document.getElementById("btn-copy-tasks-md").addEventListener("click", () => {
    if (!currentTasks.length) return;
    const lines = currentTasks.map(
      (t) => `- [${t.completed ? "x" : " "}] **${t.task}** (Due: ${t.deadline}, Owner: ${t.assignee}, Priority: ${t.priority})`
    );
    navigator.clipboard.writeText(lines.join("\n")).then(() => {
      showToast("Copied", "Tasks copied as Markdown.", "success");
    });
  });

  document.getElementById("btn-export-tasks-csv").addEventListener("click", () => {
    if (!currentTasks.length) return;
    let csv = "ID,Task,Deadline,Priority,Assignee,Completed\n";
    currentTasks.forEach((t) => {
      csv += `${t.id},"${t.task.replace(/"/g, '""')}","${t.deadline}","${t.priority}","${t.assignee}",${t.completed}\n`;
    });
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "lazyflow_tasks.csv";
    link.click();
    showToast("Downloaded", "Exported tasks to lazyflow_tasks.csv", "info");
  });
}

function renderTaskBoard() {
  const list = document.getElementById("tasks-list");
  const summaryMeta = document.getElementById("task-summary-text");
  const query = (document.getElementById("task-search-input").value || "").toLowerCase().trim();
  const filterPrio = document.getElementById("task-filter-select").value;

  list.innerHTML = "";
  const filtered = currentTasks.filter((t) => {
    const matchesQ = !query || t.task.toLowerCase().includes(query) || t.assignee.toLowerCase().includes(query);
    const matchesP = filterPrio === "all" || t.priority.toLowerCase() === filterPrio;
    return matchesQ && matchesP;
  });

  if (summaryMeta) summaryMeta.textContent = `${filtered.length} tasks visible (${currentTasks.length} total)`;

  if (filtered.length === 0) {
    list.innerHTML = `<div style="padding:1.5rem; text-align:center; color:var(--text-secondary); font-size:0.84rem;">No matching tasks found.</div>`;
    return;
  }

  filtered.forEach((t) => {
    const card = document.createElement("div");
    card.className = `task-item-card ${t.completed ? 'completed' : ''}`;

    let prioBadge = '<span class="badge priority-medium">Medium</span>';
    if (t.priority.toLowerCase() === "high") prioBadge = '<span class="badge priority-high">High</span>';
    if (t.priority.toLowerCase() === "low") prioBadge = '<span class="badge priority-low">Low</span>';

    card.innerHTML = `
      <div style="display:flex; align-items:flex-start; gap:0.65rem;">
        <input type="checkbox" style="margin-top:0.25rem; cursor:pointer;" ${t.completed ? "checked" : ""} />
        <div style="flex:1;">
          <div style="font-weight:600; font-size:0.88rem; margin-bottom:0.25rem;">${t.task}</div>
          <div style="display:flex; gap:0.45rem; align-items:center; flex-wrap:wrap; font-size:0.75rem;">
            <span style="color:var(--accent-cyan);"><i data-feather="clock" style="width:12px; height:12px;"></i> ${t.deadline}</span>
            <span style="color:var(--text-muted);">•</span>
            <span style="color:var(--text-secondary);"><i data-feather="user" style="width:12px; height:12px;"></i> ${t.assignee}</span>
            ${prioBadge}
          </div>
        </div>
      </div>
    `;

    const cb = card.querySelector("input[type=checkbox]");
    cb.addEventListener("change", (e) => {
      t.completed = e.target.checked;
      renderTaskBoard();
    });

    list.appendChild(card);
  });

  initIcons();
}

// ----------------------------------------------------
// TAB 5: Meeting Notes Intelligence
// ----------------------------------------------------
function setupMeetingNotes() {
  const input = document.getElementById("meeting-raw-input");
  const sampleBtn = document.getElementById("btn-load-sample-meeting");
  const analyzeBtn = document.getElementById("btn-analyze-meeting");
  const pushBtn = document.getElementById("btn-push-meeting-tasks");

  sampleBtn.addEventListener("click", () => {
    input.value = DEFAULT_SAMPLE_NOTES;
  });

  analyzeBtn.addEventListener("click", async () => {
    const notes = input.value.trim();
    if (!notes) {
      showToast("Notes Required", "Please enter meeting notes first.", "warning");
      return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing with Gemma 3...";

    try {
      const res = await fetch("/api/meetings/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ notes: notes, model: getSelectedModel() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      currentMeetingData = data;
      renderMeetingDigest(data);
      showToast("Meeting Analyzed", "Decisions and action items extracted.", "success");
      loadDashboardStats();
    } catch (err) {
      showToast("Analysis Error", err.message, "error");
    } finally {
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = "Synthesize Notes";
    }
  });

  pushBtn.addEventListener("click", () => {
    if (!currentMeetingData || !currentMeetingData.action_items.length) {
      showToast("No Action Items", "Synthesize meeting notes first.", "warning");
      return;
    }

    currentMeetingData.action_items.forEach((item, idx) => {
      currentTasks.push({
        id: currentTasks.length + 1,
        task: item.task,
        deadline: item.deadline || "Review needed",
        priority: "High",
        assignee: item.owner || "Unassigned",
        completed: false,
      });
    });

    showToast("Pushed to Tasks", `Added ${currentMeetingData.action_items.length} items to Task Board.`, "success");
    switchTab("tab-tasks");
    renderTaskBoard();
  });
}

function renderMeetingDigest(data) {
  document.getElementById("meeting-empty-state").style.display = "none";
  document.getElementById("meeting-content-view").style.display = "flex";

  document.getElementById("meeting-summary-text").textContent = data.summary;

  const decisionsList = document.getElementById("meeting-decisions-list");
  decisionsList.innerHTML = "";
  (data.decisions || []).forEach((d) => {
    const item = document.createElement("div");
    item.innerHTML = `✓ ${d}`;
    decisionsList.appendChild(item);
  });

  const actionsList = document.getElementById("meeting-actions-list");
  actionsList.innerHTML = "";
  (data.action_items || []).forEach((a) => {
    const item = document.createElement("div");
    item.innerHTML = `⚡ <strong>${a.task}</strong> — Owner: <em>${a.owner}</em> | Due: <span style="color:var(--accent-cyan);">${a.deadline}</span>`;
    actionsList.appendChild(item);
  });

  const qList = document.getElementById("meeting-questions-list");
  qList.innerHTML = "";
  (data.unresolved_questions || []).forEach((q) => {
    const item = document.createElement("div");
    item.innerHTML = `❓ ${q}`;
    qList.appendChild(item);
  });
}

// ----------------------------------------------------
// TAB 6: Smart Renamer
// ----------------------------------------------------
function setupSmartRenamer() {
  const pathInput = document.getElementById("renamer-path-input");
  const sampleBtn = document.getElementById("btn-renamer-sample-folder");
  const conventionSelect = document.getElementById("renamer-convention-select");
  const analyzeBtn = document.getElementById("btn-analyze-renamer");
  const openModalBtn = document.getElementById("btn-open-renamer-modal");
  const confirmApplyBtn = document.getElementById("btn-confirm-renamer-apply");
  const checkAll = document.getElementById("renamer-check-all");

  sampleBtn.addEventListener("click", () => {
    pathInput.value = DEFAULT_SAMPLE_FOLDER;
  });

  analyzeBtn.addEventListener("click", async () => {
    const path = pathInput.value.trim();
    if (!path) {
      showToast("Path Required", "Please enter a folder path.", "warning");
      return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing with Gemma 3...";

    try {
      const res = await fetch("/api/namer/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          folder_path: path,
          convention: conventionSelect.value,
          use_ai: true,
          model: getSelectedModel(),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      currentRenamerSuggestions = data.suggestions || [];
      renderRenamerDiffTable(data);
      showToast("Renamer Ready", `Analyzed ${data.total_files} files.`, "info");
    } catch (err) {
      showToast("Renamer Error", err.message, "error");
    } finally {
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = "Analyze & Preview";
    }
  });

  checkAll.addEventListener("change", (e) => {
    document.querySelectorAll(".renamer-checkbox").forEach((cb) => (cb.checked = e.target.checked));
    updateRenamerCount();
  });

  openModalBtn.addEventListener("click", () => {
    const selected = getApprovedRenames();
    if (!selected.length) {
      showToast("No Selection", "Please check at least one file to rename.", "warning");
      return;
    }
    document.getElementById("modal-rename-count").textContent = selected.length;
    document.getElementById("modal-renamer-folder").textContent = pathInput.value.trim();
    openModal("renamer-modal");
  });

  confirmApplyBtn.addEventListener("click", async () => {
    const approved = getApprovedRenames();
    closeModal("renamer-modal");

    try {
      const res = await fetch("/api/namer/apply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          folder_path: pathInput.value.trim(),
          approved_renames: approved,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      showToast("Renames Applied", `Safely renamed ${data.renamed_count} files.`, "success");
      loadDashboardStats();
      analyzeBtn.click();
    } catch (err) {
      showToast("Rename Error", err.message, "error");
    }
  });
}

function getApprovedRenames() {
  const results = [];
  const rows = document.querySelectorAll("#renamer-tbody tr");
  rows.forEach((row) => {
    const cb = row.querySelector(".renamer-checkbox");
    if (cb && cb.checked) {
      const orig = cb.getAttribute("data-original");
      const inp = row.querySelector(".renamer-input");
      if (orig && inp) {
        results.push({ original_name: orig, suggested_name: inp.value.trim() });
      }
    }
  });
  return results;
}

function updateRenamerCount() {
  const count = document.querySelectorAll(".renamer-checkbox:checked").length;
  const countSpan = document.getElementById("renamer-checked-count");
  if (countSpan) countSpan.textContent = count;
}

function renderRenamerDiffTable(data) {
  const aiCard = document.getElementById("renamer-ai-card");
  const aiRec = document.getElementById("renamer-ai-recommendation");
  const tableContainer = document.getElementById("renamer-table-container");
  const tbody = document.getElementById("renamer-tbody");

  tbody.innerHTML = "";

  if (data.folder_structure_recommendation) {
    aiRec.innerHTML = marked.parse(data.folder_structure_recommendation);
    aiCard.style.display = "block";
  }

  data.suggestions.forEach((item) => {
    const tr = document.createElement("tr");
    const isChanged = item.original_name !== item.suggested_name;

    tr.innerHTML = `
      <td><input type="checkbox" class="renamer-checkbox" data-original="${item.original_name}" ${isChanged ? "checked" : ""} /></td>
      <td style="font-weight:600;">${item.original_name}</td>
      <td><input type="text" class="input-field renamer-input" value="${item.suggested_name}" style="padding:0.25rem 0.5rem; font-size:0.8rem;" /></td>
      <td><span class="badge ${isChanged ? "priority-low" : "badge-other"}">${item.reason}</span></td>
    `;

    tr.querySelector(".renamer-checkbox").addEventListener("change", updateRenamerCount);
    tbody.appendChild(tr);
  });

  tableContainer.style.display = "block";
  updateRenamerCount();
  initIcons();
}

// ----------------------------------------------------
// TAB 7: Semantic & Local File Search
// ----------------------------------------------------
function setupSearch() {
  const queryInput = document.getElementById("search-query-input");
  const folderInput = document.getElementById("search-folder-input");
  const searchBtn = document.getElementById("btn-run-search");
  const list = document.getElementById("search-results-list");
  const meta = document.getElementById("search-results-meta");

  async function runSearch() {
    const q = queryInput.value.trim();
    const folder = folderInput.value.trim();
    if (!q || !folder) {
      showToast("Missing Parameters", "Please provide a query and folder path.", "warning");
      return;
    }

    searchBtn.disabled = true;
    searchBtn.textContent = "Searching...";

    try {
      const res = await fetch("/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, folder_path: folder }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      meta.textContent = `${data.total_results} matching documents`;
      list.innerHTML = "";

      if (data.results.length === 0) {
        list.innerHTML = `<div style="padding:2rem; text-align:center; color:var(--text-secondary);">No documents matched "${q}".</div>`;
        return;
      }

      data.results.forEach((r) => {
        const item = document.createElement("div");
        item.className = "passage-card";
        item.innerHTML = `
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
            <div style="font-weight:600; color:var(--accent-cyan); font-size:0.86rem;">📄 ${r.filename}</div>
            <span class="badge badge-doc">${r.match_count} matches</span>
          </div>
          <div style="font-size:0.8rem; color:var(--text-main); font-family:var(--font-mono); background:var(--bg-input); padding:0.45rem; border-radius:var(--radius-xs); margin-bottom:0.25rem;">
            ${r.excerpt}
          </div>
          <div style="font-size:0.72rem; color:var(--text-muted);">${r.reason} • Path: ${r.path}</div>
        `;
        list.appendChild(item);
      });

      showToast("Search Complete", `Found ${data.total_results} matching files.`, "success");
    } catch (err) {
      showToast("Search Error", err.message, "error");
    } finally {
      searchBtn.disabled = false;
      searchBtn.textContent = "Search Files";
    }
  }

  searchBtn.addEventListener("click", runSearch);
  queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") runSearch();
  });
}

// ----------------------------------------------------
// TAB 8: Automation Rules Engine
// ----------------------------------------------------
function setupRules() {
  const saveBtn = document.getElementById("btn-save-rule");

  saveBtn.addEventListener("click", async () => {
    const name = document.getElementById("rule-name-input").value.trim();
    const condType = document.getElementById("rule-cond-type").value;
    const condVal = document.getElementById("rule-cond-val").value.trim();
    const actType = document.getElementById("rule-action-type").value;
    const actVal = document.getElementById("rule-action-val").value.trim();

    if (!name || !condVal || !actVal) {
      showToast("Incomplete Rule", "Please fill in all rule fields.", "warning");
      return;
    }

    try {
      const res = await fetch("/api/rules", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: name,
          condition_type: condType,
          condition_value: condVal,
          action_type: actType,
          action_value: actVal,
          enabled: true,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      showToast("Rule Created", `Added rule: ${name}`, "success");
      loadRules();
    } catch (err) {
      showToast("Rule Error", err.message, "error");
    }
  });
}

async function loadRules() {
  try {
    const res = await fetch("/api/rules");
    if (!res.ok) return;
    const data = await res.json();
    const tbody = document.getElementById("rules-tbody");
    tbody.innerHTML = "";

    data.rules.forEach((r) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td style="font-weight:600;">${r.name}</td>
        <td><code>${r.condition_type} == '${r.condition_value}'</code></td>
        <td><code>${r.action_type} -> '${r.action_value}'</code></td>
        <td>
          <button class="btn btn-secondary btn-sm" onclick="toggleRule(${r.id})">
            ${r.enabled ? '🟢 Enabled' : '⚪ Disabled'}
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.warn("Rules load error:", err);
  }
}

async function toggleRule(id) {
  try {
    const res = await fetch(`/api/rules/${id}/toggle`, { method: "POST" });
    if (res.ok) {
      loadRules();
      showToast("Rule Toggled", "Rule status updated.", "info");
    }
  } catch (err) {
    showToast("Error", "Could not toggle rule.", "error");
  }
}

// ----------------------------------------------------
// TAB 9: Productivity Analytics
// ----------------------------------------------------
function setupAnalytics() {
  // Bound to tab activation
}

async function loadAnalytics() {
  try {
    const res = await fetch("/api/history");
    if (!res.ok) return;
    const data = await res.json();

    const tbody = document.getElementById("analytics-history-tbody");
    tbody.innerHTML = "";

    const acts = data.activities || [];
    document.getElementById("analytics-total-ops").textContent = acts.length;

    acts.slice().reverse().forEach((a) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td style="font-family:var(--font-mono); font-size:0.75rem;">${a.id}</td>
        <td><span class="badge ${a.type || 'system'}">${a.action}</span></td>
        <td>${a.detail}</td>
        <td style="font-family:var(--font-mono); font-size:0.75rem; color:var(--text-muted);">${a.timestamp}</td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.warn("Analytics load error:", err);
  }
}

// ----------------------------------------------------
// TAB 10: Local Assistant Chat
// ----------------------------------------------------
function setupChat() {
  const input = document.getElementById("chat-user-input");
  const sendBtn = document.getElementById("btn-chat-send");
  const clearBtn = document.getElementById("btn-clear-chat");
  const box = document.getElementById("chat-messages-box");

  async function sendMsg() {
    const text = input.value.trim();
    if (!text) return;

    appendChatBubble("user", text);
    input.value = "";
    chatHistory.push({ role: "user", content: text });

    const loading = appendChatBubble("assistant", "Thinking with Gemma 3...");

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: chatHistory, model: getSelectedModel() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error);

      loading.innerHTML = marked.parse(data.content);
      chatHistory.push({ role: "assistant", content: data.content });
    } catch (err) {
      loading.textContent = "Error: " + err.message;
      showToast("Assistant Error", err.message, "error");
    }
  }

  if (sendBtn) sendBtn.addEventListener("click", sendMsg);
  if (input) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") sendMsg();
    });
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      chatHistory = [];
      box.innerHTML = `
        <div class="chat-bubble assistant">
          Conversation history cleared. How can I help you today?
        </div>
      `;
      showToast("Cleared", "Chat history reset.", "info");
    });
  }
}

function setChatPrompt(prompt) {
  const inp = document.getElementById("chat-user-input");
  if (inp) {
    inp.value = prompt;
    inp.focus();
  }
}

function appendChatBubble(role, content) {
  const box = document.getElementById("chat-messages-box");
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${role}`;
  bubble.textContent = content;
  box.appendChild(bubble);
  box.scrollTop = box.scrollHeight;
  return bubble;
}

// ----------------------------------------------------
// Modals & Accessibility
// ----------------------------------------------------
function openModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.add("open");
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.remove("open");
}

function setupKeyboardShortcuts() {
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
      const sidebar = document.getElementById("app-sidebar");
      if (sidebar && sidebar.classList.contains("mobile-open")) {
        sidebar.classList.remove("mobile-open");
      }
    }
  });
}
