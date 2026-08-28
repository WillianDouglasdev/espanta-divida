from __future__ import annotations

import json
import os
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Mapping

import httpx

from api.schemas.dashboard import DemoDashboard
from api.schemas.explanation import ExplanationResponse, ExplanationSource

DEFAULT_AI_TIMEOUT_SECONDS = 6.0


@dataclass(frozen=True)
class AIExplanationSettings:
    enabled: bool
    api_key: str
    base_url: str
    model: str
    timeout_seconds: float = DEFAULT_AI_TIMEOUT_SECONDS


def get_ai_explanation_settings(
    environ: Mapping[str, str] | None = None,
) -> AIExplanationSettings:
    source = environ if environ is not None else os.environ
    enabled = source.get("AI_ENABLED", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

    return AIExplanationSettings(
        enabled=enabled,
        api_key=source.get("AI_API_KEY", "").strip(),
        base_url=source.get("AI_BASE_URL", "").strip(),
        model=source.get("AI_MODEL", "").strip(),
    )


def build_explanation_context(dashboard: DemoDashboard) -> dict[str, Any]:
    metrics = dashboard.metrics

    return {
        "diagnosis": {
            "stage": dashboard.diagnosis.stage,
            "summary": dashboard.diagnosis.summary,
            "next_step": dashboard.next_step,
            "primary_risk": dashboard.primary_risk,
        },
        "metrics": {
            "monthly_income": _decimal_to_string(metrics.monthly_income),
            "monthly_expenses": _decimal_to_string(metrics.monthly_expenses),
            "monthly_debt_payments": _decimal_to_string(
                metrics.monthly_debt_payments
            ),
            "total_active_debt": _decimal_to_string(metrics.total_active_debt),
            "monthly_balance": _decimal_to_string(metrics.monthly_balance),
            "available_margin": _decimal_to_string(metrics.available_margin),
            "expense_commitment_percentage": _decimal_to_string(
                metrics.expense_commitment_percentage
            ),
            "debt_commitment_percentage": _decimal_to_string(
                metrics.debt_commitment_percentage
            ),
        },
        "radar": [
            {
                "severity": insight.severity,
                "title": insight.title,
                "message": insight.message,
            }
            for insight in dashboard.insights
        ],
        "diagnosis_reasons": [
            {
                "title": reason.title,
                "detail": reason.detail,
                "tone": reason.tone,
            }
            for reason in dashboard.diagnosis_reasons
        ],
        "featured_projection": dashboard.featured_projection,
    }


def explain_dashboard(
    dashboard: DemoDashboard,
    settings: AIExplanationSettings | None = None,
    transport: httpx.BaseTransport | None = None,
) -> ExplanationResponse:
    context = build_explanation_context(dashboard)
    active_settings = settings or get_ai_explanation_settings()

    if not _can_call_ai(active_settings):
        return _deterministic_explanation(context)

    try:
        explanation = _request_ai_explanation(active_settings, context, transport)
    except (httpx.HTTPError, IndexError, KeyError, TypeError, ValueError):
        return _deterministic_explanation(context)

    if not explanation:
        return _deterministic_explanation(context)

    return ExplanationResponse(source=ExplanationSource.AI, explanation=explanation)


def _can_call_ai(settings: AIExplanationSettings) -> bool:
    return bool(
        settings.enabled and settings.api_key and settings.base_url and settings.model
    )


def _request_ai_explanation(
    settings: AIExplanationSettings,
    context: Mapping[str, Any],
    transport: httpx.BaseTransport | None,
) -> str:
    client_args: dict[str, Any] = {"timeout": settings.timeout_seconds}
    if transport is not None:
        client_args["transport"] = transport

    with httpx.Client(**client_args) as client:
        response = client.post(
            f"{settings.base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {settings.api_key}"},
            json={
                "model": settings.model,
                "temperature": 0.2,
                "max_tokens": 420,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Voce explica resultados financeiros ja calculados por "
                            "um sistema deterministico. Nao invente valores, nao "
                            "recalcule metricas, nao altere diagnostico, etapa, "
                            "severidade, alertas ou projecoes. Nao prometa "
                            "resultados e nao aja como consultor financeiro. "
                            "Responda em portugues claro, em 2 ou 3 paragrafos curtos."
                        ),
                    },
                    {
                        "role": "user",
                        "content": json.dumps(context, ensure_ascii=False),
                    },
                ],
            },
        )
        response.raise_for_status()

    payload = response.json()
    content = payload["choices"][0]["message"]["content"]
    if not isinstance(content, str):
        raise TypeError("AI response content must be a string.")

    return content.strip()


def _deterministic_explanation(
    context: Mapping[str, Any],
) -> ExplanationResponse:
    diagnosis = context["diagnosis"]
    metrics = context["metrics"]
    reasons = context["diagnosis_reasons"]

    first_reason = reasons[0]["detail"] if reasons else diagnosis["summary"]
    second_reason = reasons[1]["detail"] if len(reasons) > 1 else diagnosis["next_step"]

    explanation = (
        f"{diagnosis['summary']} O principal ponto de atencao identificado pelo "
        f"sistema e: {diagnosis['primary_risk']}. A margem disponivel atual e "
        f"de R$ {metrics['available_margin']}."
        "\n\n"
        f"{first_reason} {second_reason} O proximo passo sugerido e: "
        f"{diagnosis['next_step']}"
    )

    return ExplanationResponse(
        source=ExplanationSource.DETERMINISTIC,
        explanation=explanation,
    )


def _decimal_to_string(value: Decimal) -> str:
    return format(value.quantize(Decimal("0.01")), "f")
