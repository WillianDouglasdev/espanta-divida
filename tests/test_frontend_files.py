from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_frontend_file(path: str) -> str:
    return (ROOT / "frontend" / path).read_text(encoding="utf-8")


def test_landing_links_to_demo_dashboard() -> None:
    html = read_frontend_file("index.html")

    assert "EspantaD&iacute;vida" in html
    assert "Testar demonstra&ccedil;&atilde;o" in html
    assert 'href="app.html"' in html
    assert "Sistema demonstrativo de diagn&oacute;stico financeiro" in html
    assert "projeto demonstrativo de portf&oacute;lio" in html
    assert "Jornada de Recupera&ccedil;&atilde;o" in html
    assert "sem cara de banco" in html


def test_dashboard_has_required_demo_sections() -> None:
    html = read_frontend_file("app.html")

    for expected in (
        "Vis&atilde;o Geral",
        "public-demo-banner",
        "Resumo Executivo",
        "Sua situa&ccedil;&atilde;o financeira",
        "executive-risk",
        "executive-action",
        "executive-margin",
        "executive-projection",
        "diagnosis-reasons",
        "explain-diagnosis",
        "explanation-source",
        "explanation-output",
        "metric-income",
        "metric-expenses",
        "metric-debts",
        "metric-margin",
        "expense-bar",
        "debt-bar",
        "recovery-journey",
        "Radar Financeiro",
        "insight-list",
        "Evolu&ccedil;&atilde;o financeira",
        "monthly-history-chart",
        "category-chart",
        "dashboard-view",
        "transactions-view",
        "debts-view",
        "planning-view",
        "transaction-form",
        "transaction-list",
        "export-transactions-csv",
        "debt-form",
        "debt-management-list",
        "savings-goal-form",
        "purchase-goal-form",
        "reset-demo",
        "reset-demo-hint",
        "savings-goal-state",
        "purchase-goal-state",
        "Compra planejada",
        "purchase-plan",
        "debt-list",
        "next-step",
    ):
        assert expected in html


def test_dashboard_javascript_fetches_demo_endpoint() -> None:
    js = read_frontend_file("js/app.js")

    assert 'const LOCAL_API_BASE_URL = "http://127.0.0.1:8000";' in js
    assert "window.ESPANTA_API_BASE_URL" in js
    assert "function apiUrl(path)" in js
    assert "/demo/dashboard" in js
    assert "/demo/mode" in js
    assert "/demo/explanation" in js
    assert "renderError" in js
    assert "formatMoney" in js
    assert "renderInsights" in js
    assert "renderPurchaseProjection" in js
    assert "renderHistory" in js
    assert "renderExecutiveSummary" in js
    assert "renderDiagnosisReasons" in js
    assert "severityDisplay" in js
    assert "record-${transaction.transaction_type}" in js
    assert "/profiles/${demoState.profileId}/transactions" in js
    assert "/profiles/${demoState.profileId}/transactions.csv" in js
    assert "/profiles/${demoState.profileId}/debts" in js
    assert "/demo/reset" in js
    assert "window.confirm" not in js
    assert "resetConfirmationPending" in js
    assert "resizeCharts" in js
    assert "AI_API_KEY" not in js
    assert "SUPABASE_KEY" not in js
    assert "SUPABASE_URL" not in js


def test_dashboard_frontend_handles_public_read_only_mode() -> None:
    html = read_frontend_file("app.html")
    js = read_frontend_file("js/app.js")

    assert "Modo demonstra&ccedil;&atilde;o p&uacute;blica" in html
    assert "publicReadOnly" in js
    assert "applyPublicDemoMode" in js
    assert "preventPublicWrite" in js


def test_diagnosis_reason_marker_layout_keeps_icon_centered() -> None:
    css = read_frontend_file("css/styles.css")

    assert ".reason-mark" in css
    assert "display: inline-flex;" in css
    assert "align-items: center;" in css
    assert "justify-content: center;" in css
    assert "flex: 0 0 28px;" in css
    assert ".reason-item > div > span" in css
    assert ".reason-item span {\n  color: var(--ed-muted);" not in css


def test_dashboard_uses_chartjs_cdn_without_npm_bundle() -> None:
    html = read_frontend_file("app.html")

    assert "https://cdn.jsdelivr.net/npm/chart.js@4.5.0/dist/chart.umd.min.js" in html


def test_forms_have_labels_for_accessibility() -> None:
    html = read_frontend_file("app.html")

    for field_id in (
        "transaction-type",
        "transaction-description",
        "transaction-amount",
        "transaction-category",
        "transaction-date",
        "debt-name",
        "debt-current-amount",
        "debt-monthly-payment",
        "debt-due-day",
        "debt-status",
        "savings-name",
        "savings-target",
        "savings-current",
        "savings-monthly",
        "purchase-name",
        "purchase-target",
        "purchase-monthly",
    ):
        assert f'for="{field_id}"' in html


def test_dashboard_main_sections_follow_reading_order() -> None:
    html = read_frontend_file("app.html")

    metric_index = html.index("metrics-grid")
    radar_index = html.index("Radar Financeiro")
    journey_index = html.index("Jornada de recupera&ccedil;&atilde;o")
    history_index = html.index("Evolu&ccedil;&atilde;o financeira")
    purchase_index = html.index("Compra planejada")
    debt_index = html.index("Suas d&iacute;vidas")

    assert metric_index < radar_index < journey_index < history_index < purchase_index < debt_index


def test_empty_states_and_feedback_messages_are_present() -> None:
    js = read_frontend_file("js/app.js")
    html = read_frontend_file("app.html")

    assert "Voc&ecirc; ainda n&atilde;o cadastrou nenhuma movimenta&ccedil;&atilde;o." in js
    assert "Voc&ecirc; ainda n&atilde;o cadastrou nenhuma d&iacute;vida." in js
    assert "Voc\\u00ea ainda n\\u00e3o cadastrou uma meta de economia." in js
    assert "Voc\\u00ea ainda n\\u00e3o cadastrou uma compra planejada." in js
    assert "Demonstra\\u00e7\\u00e3o restaurada." in js
    assert "action-feedback" in html
