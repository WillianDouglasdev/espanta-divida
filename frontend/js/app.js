const LOCAL_API_BASE_URL = "http://127.0.0.1:8000";
const API_BASE_URL = resolveApiBaseUrl();

const demoState = {
  profileId: null,
  transactions: [],
  debts: [],
  debtProjections: [],
  publicReadOnly: false,
  publicReadOnlyMessage: "Modo demonstra\u00e7\u00e3o p\u00fablica: altera\u00e7\u00f5es est\u00e3o desabilitadas.",
};

const stageDisplay = {
  CRITICAL: { label: "Cr\u00edtico", className: "stage-critical" },
  STABILIZATION: { label: "Estabiliza\u00e7\u00e3o", className: "stage-stabilization" },
  CONTROL: { label: "Controle", className: "stage-control" },
  RECOVERY: { label: "Recupera\u00e7\u00e3o", className: "stage-recovery" },
};

const statusDisplay = {
  active: "Ativa",
  paused: "Pausada",
  paid: "Paga",
};

const transactionTypeDisplay = {
  income: "Receita",
  expense: "Despesa",
};

const purchaseProjectionStatusDisplay = {
  NOT_RECOMMENDED: "Nao recomendada",
  CAUTION: "Atencao",
  VIABLE: "Viavel",
};

const severityDisplay = {
  INFO: "Informa\u00e7\u00e3o",
  ATTENTION: "Aten\u00e7\u00e3o",
  ALERT: "Alerta",
};

const reasonMarks = {
  positive: "OK",
  info: "i",
  attention: "!",
  alert: "!",
};

const elements = {
  navButtons: document.querySelectorAll("[data-view-target]"),
  views: document.querySelectorAll(".app-view"),
  actionFeedback: document.querySelector("#action-feedback"),
  publicDemoBanner: document.querySelector("#public-demo-banner"),
  stageLabel: document.querySelector("#stage-label"),
  stageSummary: document.querySelector("#stage-summary"),
  stageBadge: document.querySelector("#stage-badge"),
  executiveRisk: document.querySelector("#executive-risk"),
  executiveAction: document.querySelector("#executive-action"),
  executiveMargin: document.querySelector("#executive-margin"),
  executiveProjection: document.querySelector("#executive-projection"),
  diagnosisReasons: document.querySelector("#diagnosis-reasons"),
  explainDiagnosis: document.querySelector("#explain-diagnosis"),
  explanationSource: document.querySelector("#explanation-source"),
  explanationOutput: document.querySelector("#explanation-output"),
  dashboardError: document.querySelector("#dashboard-error"),
  periodLabel: document.querySelector("#period-label"),
  income: document.querySelector("#metric-income"),
  expenses: document.querySelector("#metric-expenses"),
  debts: document.querySelector("#metric-debts"),
  margin: document.querySelector("#metric-margin"),
  expensePercentage: document.querySelector("#expense-percentage"),
  debtPercentage: document.querySelector("#debt-percentage"),
  expenseBar: document.querySelector("#expense-bar"),
  debtBar: document.querySelector("#debt-bar"),
  insightList: document.querySelector("#insight-list"),
  purchasePlan: document.querySelector("#purchase-plan"),
  debtList: document.querySelector("#debt-list"),
  nextStep: document.querySelector("#next-step"),
  historyEmpty: document.querySelector("#history-empty"),
  monthlyHistoryChart: document.querySelector("#monthly-history-chart"),
  categoryChart: document.querySelector("#category-chart"),
  transactionForm: document.querySelector("#transaction-form"),
  transactionType: document.querySelector("#transaction-type"),
  transactionDescription: document.querySelector("#transaction-description"),
  transactionAmount: document.querySelector("#transaction-amount"),
  transactionCategoryGroup: document.querySelector("#transaction-category-group"),
  transactionCategory: document.querySelector("#transaction-category"),
  transactionDate: document.querySelector("#transaction-date"),
  transactionList: document.querySelector("#transaction-list"),
  exportTransactionsCsv: document.querySelector("#export-transactions-csv"),
  debtForm: document.querySelector("#debt-form"),
  debtId: document.querySelector("#debt-id"),
  debtName: document.querySelector("#debt-name"),
  debtCurrentAmount: document.querySelector("#debt-current-amount"),
  debtMonthlyPayment: document.querySelector("#debt-monthly-payment"),
  debtDueDay: document.querySelector("#debt-due-day"),
  debtStatus: document.querySelector("#debt-status"),
  debtCancelEdit: document.querySelector("#debt-cancel-edit"),
  debtManagementList: document.querySelector("#debt-management-list"),
  savingsGoalForm: document.querySelector("#savings-goal-form"),
  savingsName: document.querySelector("#savings-name"),
  savingsTarget: document.querySelector("#savings-target"),
  savingsCurrent: document.querySelector("#savings-current"),
  savingsMonthly: document.querySelector("#savings-monthly"),
  deleteSavingsGoal: document.querySelector("#delete-savings-goal"),
  purchaseGoalForm: document.querySelector("#purchase-goal-form"),
  purchaseName: document.querySelector("#purchase-name"),
  purchaseTarget: document.querySelector("#purchase-target"),
  purchaseMonthly: document.querySelector("#purchase-monthly"),
  deletePurchaseGoal: document.querySelector("#delete-purchase-goal"),
  resetDemo: document.querySelector("#reset-demo"),
  resetDemoHint: document.querySelector("#reset-demo-hint"),
  savingsGoalState: document.querySelector("#savings-goal-state"),
  purchaseGoalState: document.querySelector("#purchase-goal-state"),
};

let monthlyHistoryChartInstance = null;
let categoryChartInstance = null;
let resetConfirmationPending = false;

function resolveApiBaseUrl() {
  if (typeof window.ESPANTA_API_BASE_URL === "string") {
    return window.ESPANTA_API_BASE_URL.replace(/\/$/, "");
  }

  if (["127.0.0.1", "localhost"].includes(window.location.hostname)) {
    return LOCAL_API_BASE_URL;
  }

  return "";
}

function apiUrl(path) {
  return `${API_BASE_URL}${path}`;
}

function formatMoney(value) {
  return Number(value).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

function formatPercentage(value) {
  return `${Number(value).toLocaleString("pt-BR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}%`;
}

function formatChartCurrency(value) {
  return Number(value).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0,
  });
}

function formatDate(value) {
  if (!value) {
    return "--";
  }
  const [year, month, day] = value.split("-");
  return `${day}/${month}/${year}`;
}

function formatProjectionDate(value) {
  return value ? formatDate(value) : "Sem previs\u00e3o";
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setProgress(element, percentage) {
  const value = Math.max(0, Math.min(Number(percentage), 100));
  element.style.width = `${value}%`;
  element.setAttribute("aria-valuenow", value.toFixed(2));
}

function showFeedback(message, type = "success") {
  if (!elements.actionFeedback) {
    return;
  }
  elements.actionFeedback.textContent = message;
  elements.actionFeedback.className = `alert alert-${type}`;
  elements.actionFeedback.setAttribute("role", type === "danger" ? "alert" : "status");
}

function isPublicReadOnly() {
  return demoState.publicReadOnly;
}

function preventPublicWrite() {
  if (!isPublicReadOnly()) {
    return false;
  }

  showFeedback(demoState.publicReadOnlyMessage, "warning");
  return true;
}

function applyPublicDemoMode() {
  if (elements.publicDemoBanner) {
    elements.publicDemoBanner.textContent = demoState.publicReadOnlyMessage;
    elements.publicDemoBanner.classList.toggle("d-none", !isPublicReadOnly());
  }

  document
    .querySelectorAll(
      [
        "#transaction-form input",
        "#transaction-form select",
        "#transaction-form button",
        "#debt-form input",
        "#debt-form select",
        "#debt-form button",
        "#savings-goal-form input",
        "#savings-goal-form button",
        "#purchase-goal-form input",
        "#purchase-goal-form button",
        "#reset-demo",
      ].join(", "),
    )
    .forEach((control) => {
      control.disabled = isPublicReadOnly();
    });
}

function clearFeedback() {
  if (!elements.actionFeedback) {
    return;
  }
  elements.actionFeedback.textContent = "";
  elements.actionFeedback.className = "alert d-none";
}

async function apiRequest(path, options = {}) {
  const requestOptions = {
    method: options.method || "GET",
    headers: {},
  };

  if (options.body !== undefined) {
    requestOptions.headers["Content-Type"] = "application/json";
    requestOptions.body = JSON.stringify(options.body);
  }

  const response = await fetch(apiUrl(path), requestOptions);
  if (response.status === 204) {
    return null;
  }

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(errorMessageFromResponse(response.status, payload));
  }

  return payload;
}

async function loadDemoMode() {
  try {
    const mode = await apiRequest("/demo/mode");
    demoState.publicReadOnly = Boolean(mode.read_only);
    demoState.publicReadOnlyMessage = mode.message || demoState.publicReadOnlyMessage;
  } catch (error) {
    demoState.publicReadOnly = false;
  }

  applyPublicDemoMode();
}

function errorMessageFromResponse(status, payload) {
  if (status === 422) {
    return "Campo inv\u00e1lido. Revise os valores informados.";
  }
  if (payload && typeof payload.detail === "string") {
    return payload.detail;
  }
  if (status === 404) {
    return "Recurso n\u00e3o encontrado.";
  }
  if (status === 503) {
    return "API indispon\u00edvel ou banco n\u00e3o configurado.";
  }
  return "N\u00e3o foi poss\u00edvel concluir a a\u00e7\u00e3o.";
}

function showView(viewId) {
  elements.views.forEach((view) => {
    view.classList.toggle("active", view.id === viewId);
  });
  elements.navButtons.forEach((button) => {
    const isActive = button.dataset.viewTarget === viewId;
    button.classList.toggle("active", isActive);
    button.setAttribute("aria-current", isActive ? "page" : "false");
  });
  cancelResetConfirmation();
  clearFeedback();
  if (viewId === "dashboard-view") {
    resizeCharts();
  }
}

function renderStage(diagnosis) {
  const display = stageDisplay[diagnosis.stage] || stageDisplay.STABILIZATION;
  elements.stageLabel.textContent = display.label;
  elements.stageSummary.textContent = diagnosis.summary;
  elements.stageBadge.textContent = display.label;
  elements.stageBadge.className = `stage-badge ${display.className}`;

  document.querySelectorAll(".journey-step").forEach((step) => {
    step.classList.toggle("active", step.dataset.stage === diagnosis.stage);
  });
}

function renderExecutiveSummary(data) {
  elements.executiveRisk.textContent = data.primary_risk || "Nenhum risco prioritario agora.";
  elements.executiveAction.textContent = data.next_step;
  elements.executiveMargin.textContent = formatMoney(data.metrics.available_margin);
  elements.executiveProjection.textContent = data.featured_projection || "Sem projecao confiavel agora.";
  renderDiagnosisReasons(data.diagnosis_reasons || []);
}

function renderDiagnosisReasons(reasons) {
  if (!reasons.length) {
    elements.diagnosisReasons.innerHTML = '<p class="empty-state">Sem raz&otilde;es suficientes para explicar o diagn&oacute;stico.</p>';
    return;
  }

  elements.diagnosisReasons.innerHTML = reasons
    .map((reason) => {
      const tone = reason.tone || "info";
      return `
        <article class="reason-item reason-${tone}">
          <span class="reason-mark">${reasonMarks[tone] || "i"}</span>
          <div>
            <strong>${escapeHtml(reason.title)}</strong>
            <span>${escapeHtml(reason.detail)}</span>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderDebts(debts, projections) {
  if (!debts.length) {
    elements.debtList.innerHTML = '<p class="empty-state">Voc&ecirc; ainda n&atilde;o tem d&iacute;vidas ativas na demo.</p>';
    return;
  }

  elements.debtList.innerHTML = debts
    .map((debt) => {
      const projection = projections.find((item) => item.name === debt.name);
      const estimate = projection && projection.is_estimate_available
        ? `Estimativa: ${projection.estimated_months} meses`
        : "Estimativa indispon\u00edvel";

      return `
        <article class="debt-item">
          <div>
            <strong>${escapeHtml(debt.name)}</strong>
            <span>Pagamento mensal: ${formatMoney(debt.monthly_payment)}</span>
            <span>${escapeHtml(estimate)}</span>
          </div>
          <strong>${formatMoney(debt.current_amount)}</strong>
        </article>
      `;
    })
    .join("");
}

function renderPurchaseProjection(projection) {
  if (!projection) {
    elements.purchasePlan.innerHTML = '<p class="empty-state">Nenhuma compra planejada cadastrada.</p>';
    return;
  }

  elements.purchasePlan.innerHTML = `
    <div class="purchase-header">
      <div>
        <strong>${escapeHtml(projection.name)}</strong>
        <span>${formatMoney(projection.target_amount)}</span>
      </div>
      <span class="purchase-status status-${projection.status.toLowerCase()}">
        ${purchaseProjectionStatusDisplay[projection.status] || projection.status}
      </span>
    </div>

    <div class="purchase-progress">
      <div class="d-flex justify-content-between gap-3">
        <span>Meta inicial de 40%</span>
        <strong>${formatMoney(projection.initial_target_amount)}</strong>
      </div>
      <div class="progress" role="progressbar" aria-label="Marco inicial da compra">
        <div class="progress-bar purchase-bar"></div>
      </div>
    </div>

    <dl class="purchase-facts">
      <div>
        <dt>Economia mensal</dt>
        <dd>${formatMoney(projection.monthly_saving)}</dd>
      </div>
      <div>
        <dt>40%</dt>
        <dd>${projection.months_to_initial_target ?? "--"} meses</dd>
      </div>
      <div>
        <dt>100%</dt>
        <dd>${projection.months_to_full_target ?? "--"} meses</dd>
      </div>
      <div>
        <dt>Previsao</dt>
        <dd>${formatProjectionDate(projection.estimated_full_date)}</dd>
      </div>
    </dl>

    <p class="purchase-message">${escapeHtml(projection.message)}</p>
  `;
}

function renderInsights(insights) {
  if (!insights.length) {
    elements.insightList.innerHTML = '<p class="empty-state">Nada urgente apareceu no radar agora.</p>';
    return;
  }

  elements.insightList.innerHTML = insights
    .map(
      (insight) => `
        <article class="insight-card insight-${insight.severity.toLowerCase()}">
          <span>${severityDisplay[insight.severity] || escapeHtml(insight.severity)}</span>
          <strong>${escapeHtml(insight.title)}</strong>
          <p>${escapeHtml(insight.message)}</p>
        </article>
      `,
    )
    .join("");
}

function destroyCharts() {
  if (monthlyHistoryChartInstance) {
    monthlyHistoryChartInstance.destroy();
    monthlyHistoryChartInstance = null;
  }

  if (categoryChartInstance) {
    categoryChartInstance.destroy();
    categoryChartInstance = null;
  }
}

function resizeCharts() {
  window.setTimeout(() => {
    if (monthlyHistoryChartInstance) {
      monthlyHistoryChartInstance.resize();
    }
    if (categoryChartInstance) {
      categoryChartInstance.resize();
    }
  }, 0);
}

function renderHistory(monthlyHistory = [], currentMonthCategories = []) {
  if (!elements.monthlyHistoryChart || !elements.categoryChart || !elements.historyEmpty) {
    return;
  }

  if (!window.Chart) {
    destroyCharts();
    elements.historyEmpty.textContent = "Nao foi possivel carregar os graficos agora.";
    elements.historyEmpty.classList.remove("d-none");
    return;
  }

  const hasMonthlyHistory = monthlyHistory.length > 0;
  const hasCategories = currentMonthCategories.length > 0;
  elements.historyEmpty.classList.toggle("d-none", hasMonthlyHistory || hasCategories);

  renderMonthlyHistoryChart(monthlyHistory);
  renderCategoryChart(currentMonthCategories);
}

function renderMonthlyHistoryChart(monthlyHistory) {
  if (monthlyHistoryChartInstance) {
    monthlyHistoryChartInstance.destroy();
  }

  monthlyHistoryChartInstance = new Chart(elements.monthlyHistoryChart, {
    type: "line",
    data: {
      labels: monthlyHistory.map((item) => item.label),
      datasets: [
        {
          label: "Renda",
          data: monthlyHistory.map((item) => Number(item.income)),
          borderColor: "#136f63",
          backgroundColor: "rgba(19, 111, 99, 0.12)",
          tension: 0.25,
        },
        {
          label: "Despesas",
          data: monthlyHistory.map((item) => Number(item.expenses)),
          borderColor: "#c2412d",
          backgroundColor: "rgba(194, 65, 45, 0.12)",
          tension: 0.25,
        },
        {
          label: "Margem",
          data: monthlyHistory.map((item) => Number(item.margin)),
          borderColor: "#3267a8",
          backgroundColor: "rgba(50, 103, 168, 0.12)",
          tension: 0.25,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        intersect: false,
        mode: "index",
      },
      plugins: {
        legend: {
          position: "bottom",
        },
        tooltip: {
          callbacks: {
            label: (context) => `${context.dataset.label}: ${formatMoney(context.parsed.y)}`,
          },
        },
      },
      scales: {
        x: {
          grid: {
            display: false,
          },
        },
        y: {
          ticks: {
            callback: (value) => formatChartCurrency(value),
          },
        },
      },
    },
  });
}

function renderCategoryChart(categories) {
  if (categoryChartInstance) {
    categoryChartInstance.destroy();
  }

  categoryChartInstance = new Chart(elements.categoryChart, {
    type: "bar",
    data: {
      labels: categories.map((item) => item.category),
      datasets: [
        {
          label: "Despesas",
          data: categories.map((item) => Number(item.amount)),
          backgroundColor: ["#136f63", "#3267a8", "#f4b860", "#c2412d", "#607080", "#0f544c"],
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          callbacks: {
            label: (context) => {
              const item = categories[context.dataIndex];
              return `${formatMoney(item.amount)} (${formatPercentage(item.percentage)})`;
            },
          },
        },
      },
      scales: {
        x: {
          ticks: {
            callback: (value) => formatChartCurrency(value),
          },
        },
        y: {
          grid: {
            display: false,
          },
        },
      },
    },
  });
}

function renderDashboard(data) {
  const { metrics, diagnosis } = data;

  demoState.profileId = data.profile_id;
  demoState.debtProjections = data.debt_projections || [];
  elements.dashboardError.classList.add("d-none");
  renderStage(diagnosis);
  renderExecutiveSummary(data);
  elements.periodLabel.textContent = data.period;
  elements.income.textContent = formatMoney(metrics.monthly_income);
  elements.expenses.textContent = formatMoney(metrics.monthly_expenses);
  elements.debts.textContent = formatMoney(metrics.total_active_debt);
  elements.margin.textContent = formatMoney(metrics.available_margin);
  elements.expensePercentage.textContent = formatPercentage(metrics.expense_commitment_percentage);
  elements.debtPercentage.textContent = formatPercentage(metrics.debt_commitment_percentage);
  setProgress(elements.expenseBar, metrics.expense_commitment_percentage);
  setProgress(elements.debtBar, metrics.debt_commitment_percentage);
  renderInsights(data.insights);
  renderHistory(data.monthly_history, data.current_month_categories);
  renderPurchaseProjection(data.purchase_projection);
  renderDebts(data.debts, data.debt_projections);
  renderPlanningHighlights(data);
  elements.nextStep.textContent = data.next_step;
  setDefaultTransactionDate(data.period);
}

function renderError() {
  elements.dashboardError.classList.remove("d-none");
  elements.stageLabel.textContent = "Demonstra\u00e7\u00e3o indispon\u00edvel";
  elements.stageSummary.textContent = "A API precisa estar em execu\u00e7\u00e3o para carregar os dados calculados em Python.";
  elements.stageBadge.textContent = "Offline";
  elements.stageBadge.className = "stage-badge";
  elements.insightList.innerHTML = '<p class="empty-state">Sem radar para exibir.</p>';
  elements.purchasePlan.innerHTML = '<p class="empty-state">Sem compra planejada para exibir.</p>';
  elements.debtList.innerHTML = '<p class="empty-state">Sem dados para exibir.</p>';
  destroyCharts();
  if (elements.historyEmpty) {
    elements.historyEmpty.textContent = "Sem historico para exibir.";
    elements.historyEmpty.classList.remove("d-none");
  }
}

function renderTransactions(transactions) {
  demoState.transactions = transactions;
  const disabledAttribute = isPublicReadOnly() ? "disabled" : "";
  if (!transactions.length) {
    elements.transactionList.innerHTML = '<p class="empty-state">Voc&ecirc; ainda n&atilde;o cadastrou nenhuma movimenta&ccedil;&atilde;o.</p>';
    return;
  }

  elements.transactionList.innerHTML = [...transactions]
    .sort((a, b) => b.transaction_date.localeCompare(a.transaction_date))
    .map((transaction) => `
      <article class="record-card record-${transaction.transaction_type}">
        <div>
          <span class="record-kind">${transactionTypeDisplay[transaction.transaction_type]}</span>
          <strong>${escapeHtml(transaction.description)}</strong>
          <span>${transactionTypeDisplay[transaction.transaction_type]} - ${formatMoney(transaction.amount)}</span>
          <div class="record-meta">
            <span>${formatDate(transaction.transaction_date)}</span>
            ${transaction.category ? `<span>${escapeHtml(transaction.category)}</span>` : ""}
          </div>
        </div>
        <div class="record-actions">
          <button class="btn btn-sm btn-outline-danger" type="button" data-action="delete-transaction" data-id="${transaction.id}" ${disabledAttribute}>Excluir</button>
        </div>
      </article>
    `)
    .join("");
}

function renderDebtManagement(debts) {
  demoState.debts = debts;
  const disabledAttribute = isPublicReadOnly() ? "disabled" : "";
  if (!debts.length) {
    elements.debtManagementList.innerHTML = '<p class="empty-state">Voc&ecirc; ainda n&atilde;o cadastrou nenhuma d&iacute;vida.</p>';
    return;
  }

  elements.debtManagementList.innerHTML = debts
    .map((debt) => {
      const projection = demoState.debtProjections.find((item) => item.name === debt.name);
      const payoff = projection && projection.is_estimate_available
        ? `Quitacao estimada: ${projection.estimated_months} meses`
        : "Quitacao estimada indisponivel";

      return `
        <article class="record-card">
          <div>
            <strong>${escapeHtml(debt.name)}</strong>
            <span>Saldo: ${formatMoney(debt.current_amount)}</span>
            <span>Pagamento mensal: ${formatMoney(debt.monthly_payment)}</span>
            <div class="record-meta">
              <span>Dia ${debt.due_day}</span>
              <span>${statusDisplay[debt.status] || debt.status}</span>
              <span>${escapeHtml(payoff)}</span>
            </div>
          </div>
          <div class="record-actions">
            <button class="btn btn-sm btn-outline-secondary" type="button" data-action="edit-debt" data-id="${debt.id}" ${disabledAttribute}>Editar</button>
            <button class="btn btn-sm btn-outline-danger" type="button" data-action="delete-debt" data-id="${debt.id}" ${disabledAttribute}>Excluir</button>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderPlanningHighlights(data) {
  if (data.savings_goal_projection) {
    const savings = data.savings_goal_projection;
    const estimate = savings.is_estimate_available
      ? `${savings.estimated_months} meses`
      : "sem previsao";
    elements.savingsGoalState.innerHTML = `
      <strong>${escapeHtml(savings.name)}</strong>
      <span>Faltam ${formatMoney(savings.remaining_amount)}. Estimativa: ${estimate}.</span>
    `;
  } else {
    elements.savingsGoalState.textContent = "Voc\u00ea ainda n\u00e3o cadastrou uma meta de economia.";
  }

  if (data.purchase_projection) {
    const purchase = data.purchase_projection;
    elements.purchaseGoalState.innerHTML = `
      <strong>${escapeHtml(purchase.name)}</strong>
      <span>${formatMoney(purchase.target_amount)}. Meta inicial: ${formatMoney(purchase.initial_target_amount)}.</span>
      <span>Economia mensal: ${formatMoney(purchase.monthly_saving)}. 40% em ${purchase.months_to_initial_target ?? "--"} meses; 100% em ${purchase.months_to_full_target ?? "--"} meses.</span>
      <span>Status: ${purchaseProjectionStatusDisplay[purchase.status] || purchase.status}.</span>
      <span>${escapeHtml(purchase.message)}</span>
    `;
  } else {
    elements.purchaseGoalState.textContent = "Voc\u00ea ainda n\u00e3o cadastrou uma compra planejada.";
  }
}

function setDefaultTransactionDate(period) {
  if (!elements.transactionDate || elements.transactionDate.value || !period) {
    return;
  }
  elements.transactionDate.value = `${period}-26`;
}

async function refreshDashboard() {
  const data = await apiRequest("/demo/dashboard");
  renderDashboard(data);
  return data;
}

async function refreshTransactions() {
  if (!demoState.profileId) {
    return;
  }
  const transactions = await apiRequest(`/profiles/${demoState.profileId}/transactions`);
  renderTransactions(transactions);
}

async function refreshDebts() {
  if (!demoState.profileId) {
    return;
  }
  const debts = await apiRequest(`/profiles/${demoState.profileId}/debts`);
  renderDebtManagement(debts);
}

async function refreshPlanning() {
  if (!demoState.profileId) {
    return;
  }
  await Promise.all([loadSavingsGoal(), loadPurchaseGoal()]);
}

async function refreshAll() {
  await refreshDashboard();
  await Promise.all([refreshTransactions(), refreshDebts(), refreshPlanning()]);
}

async function loadSavingsGoal() {
  try {
    const goal = await apiRequest(`/profiles/${demoState.profileId}/savings-goal`);
    elements.savingsName.value = goal.name;
    elements.savingsTarget.value = goal.target_amount;
    elements.savingsCurrent.value = goal.current_amount;
    elements.savingsMonthly.value = goal.monthly_saving;
  } catch (error) {
    elements.savingsGoalForm.reset();
    elements.savingsGoalState.textContent = "Voc\u00ea ainda n\u00e3o cadastrou uma meta de economia.";
  }
}

async function loadPurchaseGoal() {
  try {
    const goal = await apiRequest(`/profiles/${demoState.profileId}/purchase-goal`);
    elements.purchaseName.value = goal.name;
    elements.purchaseTarget.value = goal.target_amount;
    elements.purchaseMonthly.value = goal.monthly_saving;
  } catch (error) {
    elements.purchaseGoalForm.reset();
    elements.purchaseGoalState.textContent = "Voc\u00ea ainda n\u00e3o cadastrou uma compra planejada.";
  }
}

function toggleTransactionCategory() {
  const isExpense = elements.transactionType.value === "expense";
  elements.transactionCategoryGroup.classList.toggle("d-none", !isExpense);
  elements.transactionCategory.required = isExpense;
  if (!isExpense) {
    elements.transactionCategory.value = "";
  } else if (!elements.transactionCategory.value) {
    elements.transactionCategory.value = "Alimentacao";
  }
}

function debtPayloadFromForm() {
  return {
    name: elements.debtName.value.trim(),
    current_amount: elements.debtCurrentAmount.value,
    monthly_payment: elements.debtMonthlyPayment.value,
    due_day: Number(elements.debtDueDay.value),
    status: elements.debtStatus.value,
  };
}

function clearDebtEdit() {
  elements.debtForm.reset();
  elements.debtId.value = "";
  elements.debtCancelEdit.classList.add("d-none");
}

function cancelResetConfirmation() {
  resetConfirmationPending = false;
  if (elements.resetDemo) {
    elements.resetDemo.textContent = "Restaurar demonstra\u00e7\u00e3o";
  }
  if (elements.resetDemoHint) {
    elements.resetDemoHint.classList.add("d-none");
  }
}

function fillDebtForm(debt) {
  elements.debtId.value = debt.id;
  elements.debtName.value = debt.name;
  elements.debtCurrentAmount.value = debt.current_amount;
  elements.debtMonthlyPayment.value = debt.monthly_payment;
  elements.debtDueDay.value = debt.due_day;
  elements.debtStatus.value = debt.status;
  elements.debtCancelEdit.classList.remove("d-none");
  elements.debtName.focus();
}

function bindEvents() {
  elements.navButtons.forEach((button) => {
    button.addEventListener("click", () => showView(button.dataset.viewTarget));
  });

  elements.transactionType.addEventListener("change", toggleTransactionCategory);
  elements.transactionForm.addEventListener("submit", handleTransactionSubmit);
  elements.transactionList.addEventListener("click", handleTransactionListClick);
  elements.exportTransactionsCsv.addEventListener("click", handleExportTransactionsCsv);
  elements.explainDiagnosis.addEventListener("click", handleDiagnosisExplanation);
  elements.debtForm.addEventListener("submit", handleDebtSubmit);
  elements.debtManagementList.addEventListener("click", handleDebtListClick);
  elements.debtCancelEdit.addEventListener("click", clearDebtEdit);
  elements.savingsGoalForm.addEventListener("submit", handleSavingsGoalSubmit);
  elements.purchaseGoalForm.addEventListener("submit", handlePurchaseGoalSubmit);
  elements.deleteSavingsGoal.addEventListener("click", handleDeleteSavingsGoal);
  elements.deletePurchaseGoal.addEventListener("click", handleDeletePurchaseGoal);
  elements.resetDemo.addEventListener("click", handleResetDemo);
}

async function handleTransactionSubmit(event) {
  event.preventDefault();
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  const payload = {
    transaction_type: elements.transactionType.value,
    description: elements.transactionDescription.value.trim(),
    amount: elements.transactionAmount.value,
    transaction_date: elements.transactionDate.value,
  };

  if (payload.transaction_type === "expense") {
    payload.category = elements.transactionCategory.value;
  }

  try {
    await apiRequest(`/profiles/${demoState.profileId}/transactions`, {
      method: "POST",
      body: payload,
    });
    elements.transactionForm.reset();
    toggleTransactionCategory();
    await refreshAll();
    showFeedback("Movimenta\u00e7\u00e3o salva com sucesso.");
  } catch (error) {
    showFeedback(error.message || "Erro ao salvar movimenta\u00e7\u00e3o.", "danger");
  }
}

async function handleTransactionListClick(event) {
  const button = event.target.closest("[data-action='delete-transaction']");
  if (!button) {
    return;
  }
  if (preventPublicWrite()) {
    return;
  }

  try {
    await apiRequest(`/transactions/${button.dataset.id}`, { method: "DELETE" });
    await refreshAll();
    showFeedback("Movimenta\u00e7\u00e3o removida.");
  } catch (error) {
    showFeedback(error.message || "Erro ao remover movimenta\u00e7\u00e3o.", "danger");
  }
}

async function handleExportTransactionsCsv() {
  clearFeedback();

  if (!demoState.profileId) {
    showFeedback("Carregue a demonstra\u00e7\u00e3o antes de exportar.", "warning");
    return;
  }

  elements.exportTransactionsCsv.disabled = true;
  try {
    const response = await fetch(apiUrl(`/profiles/${demoState.profileId}/transactions.csv`));
    if (!response.ok) {
      throw new Error("N\u00e3o foi poss\u00edvel exportar as movimenta\u00e7\u00f5es.");
    }

    const csvBlob = await response.blob();
    const downloadUrl = URL.createObjectURL(csvBlob);
    const downloadLink = document.createElement("a");
    downloadLink.href = downloadUrl;
    downloadLink.download = "espanta-divida-movimentacoes.csv";
    document.body.appendChild(downloadLink);
    downloadLink.click();
    downloadLink.remove();
    URL.revokeObjectURL(downloadUrl);
    showFeedback("Arquivo CSV gerado.");
  } catch (error) {
    showFeedback(error.message || "Erro ao exportar CSV.", "danger");
  } finally {
    elements.exportTransactionsCsv.disabled = false;
  }
}

async function handleDiagnosisExplanation() {
  clearFeedback();
  elements.explainDiagnosis.disabled = true;
  elements.explainDiagnosis.textContent = "Explicando...";
  elements.explanationSource.classList.add("d-none");
  elements.explanationOutput.classList.add("d-none");

  try {
    const result = await apiRequest("/demo/explanation", { method: "POST" });
    elements.explanationSource.textContent = result.source === "AI"
      ? "Explica\u00e7\u00e3o com IA"
      : "Explica\u00e7\u00e3o autom\u00e1tica";
    elements.explanationOutput.textContent = result.explanation;
    elements.explanationSource.classList.remove("d-none");
    elements.explanationOutput.classList.remove("d-none");
  } catch (error) {
    elements.explanationSource.textContent = "Explica\u00e7\u00e3o indispon\u00edvel";
    elements.explanationOutput.textContent = "N\u00e3o foi poss\u00edvel carregar a explica\u00e7\u00e3o agora.";
    elements.explanationSource.classList.remove("d-none");
    elements.explanationOutput.classList.remove("d-none");
  } finally {
    elements.explainDiagnosis.disabled = false;
    elements.explainDiagnosis.textContent = "Explicar com IA";
  }
}

async function handleDebtSubmit(event) {
  event.preventDefault();
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  const debtId = elements.debtId.value;
  const path = debtId ? `/debts/${debtId}` : `/profiles/${demoState.profileId}/debts`;
  const method = debtId ? "PATCH" : "POST";

  try {
    await apiRequest(path, { method, body: debtPayloadFromForm() });
    clearDebtEdit();
    await refreshAll();
    showFeedback("D\u00edvida salva com sucesso.");
  } catch (error) {
    showFeedback(error.message || "Erro ao salvar d\u00edvida.", "danger");
  }
}

async function handleDebtListClick(event) {
  const button = event.target.closest("[data-action]");
  if (!button) {
    return;
  }

  const debt = demoState.debts.find((item) => item.id === button.dataset.id);
  if (button.dataset.action === "edit-debt" && debt) {
    if (preventPublicWrite()) {
      return;
    }
    fillDebtForm(debt);
    return;
  }

  if (button.dataset.action === "delete-debt") {
    if (preventPublicWrite()) {
      return;
    }
    try {
      await apiRequest(`/debts/${button.dataset.id}`, { method: "DELETE" });
      clearDebtEdit();
      await refreshAll();
      showFeedback("D\u00edvida removida.");
    } catch (error) {
      showFeedback(error.message || "Erro ao remover d\u00edvida.", "danger");
    }
  }
}

async function handleSavingsGoalSubmit(event) {
  event.preventDefault();
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  try {
    await apiRequest(`/profiles/${demoState.profileId}/savings-goal`, {
      method: "PUT",
      body: {
        name: elements.savingsName.value.trim(),
        target_amount: elements.savingsTarget.value,
        current_amount: elements.savingsCurrent.value,
        monthly_saving: elements.savingsMonthly.value,
        status: "active",
      },
    });
    await refreshAll();
    showFeedback("Meta salva com sucesso.");
  } catch (error) {
    showFeedback(error.message || "Erro ao salvar meta.", "danger");
  }
}

async function handlePurchaseGoalSubmit(event) {
  event.preventDefault();
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  try {
    await apiRequest(`/profiles/${demoState.profileId}/purchase-goal`, {
      method: "PUT",
      body: {
        name: elements.purchaseName.value.trim(),
        target_amount: elements.purchaseTarget.value,
        monthly_saving: elements.purchaseMonthly.value,
        status: "planned",
      },
    });
    await refreshAll();
    showFeedback("Compra planejada salva com sucesso.");
  } catch (error) {
    showFeedback(error.message || "Erro ao salvar compra planejada.", "danger");
  }
}

async function handleDeleteSavingsGoal() {
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  try {
    await apiRequest(`/profiles/${demoState.profileId}/savings-goal`, { method: "DELETE" });
    await refreshAll();
    showFeedback("Meta removida.");
  } catch (error) {
    showFeedback(error.message || "Erro ao remover meta.", "danger");
  }
}

async function handleDeletePurchaseGoal() {
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  try {
    await apiRequest(`/profiles/${demoState.profileId}/purchase-goal`, { method: "DELETE" });
    await refreshAll();
    showFeedback("Compra planejada removida.");
  } catch (error) {
    showFeedback(error.message || "Erro ao remover compra planejada.", "danger");
  }
}

async function handleResetDemo() {
  clearFeedback();
  if (preventPublicWrite()) {
    return;
  }

  if (!resetConfirmationPending) {
    resetConfirmationPending = true;
    elements.resetDemo.textContent = "Confirmar restaura\u00e7\u00e3o";
    elements.resetDemoHint.classList.remove("d-none");
    showFeedback("A restaura\u00e7\u00e3o volta a demo para os dados originais.", "warning");
    return;
  }

  try {
    await apiRequest("/demo/reset", { method: "POST" });
    cancelResetConfirmation();
    clearDebtEdit();
    await refreshAll();
    showFeedback("Demonstra\u00e7\u00e3o restaurada.");
  } catch (error) {
    cancelResetConfirmation();
    showFeedback(error.message || "Erro ao restaurar demonstra\u00e7\u00e3o.", "danger");
  }
}

async function initializeDemo() {
  bindEvents();
  toggleTransactionCategory();
  await loadDemoMode();
  await refreshAll();
  applyPublicDemoMode();
}

if (elements.stageLabel) {
  initializeDemo().catch(() => {
    renderError();
    showFeedback("API indispon\u00edvel. Inicie a API localmente para usar a demo.", "danger");
  });
}
