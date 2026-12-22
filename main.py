import io
import math
from typing import Any

import functions_framework
import pandas as pd
from flask import Request, jsonify
from pypfopt import EfficientFrontier, exceptions, expected_returns, risk_models

ALLOWED_POST_PATHS = {"", "/", "/optimize-portfolio"}
TRADING_DAYS = 252


def _parse_float_param(form: Any, name: str) -> float:
    raw_value = form.get(name)
    if raw_value is None or str(raw_value).strip() == "":
        raise ValueError(f"El parámetro '{name}' es obligatorio.")
    try:
        value = float(raw_value)
    except ValueError as exc:
        raise ValueError(f"El parámetro '{name}' debe ser un número válido.") from exc
    return value


def _parse_csv(uploaded_file: Any) -> pd.DataFrame:
    raw_bytes = uploaded_file.read()
    if not raw_bytes or not raw_bytes.strip():
        raise ValueError("El archivo CSV está vacío.")
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes), index_col=0, encoding="utf-8-sig")
    except (UnicodeDecodeError, pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise ValueError("El archivo enviado no es un CSV UTF-8 válido.") from exc

    df.columns = df.columns.astype(str).str.strip()
    if df.shape[1] == 0 or df.columns.duplicated().any() or any(c == "" or c.startswith("Unnamed:") for c in df.columns):
        raise ValueError("El CSV debe tener tickers válidos y sin encabezados duplicados.")
    try:
        df = df.astype(float)
    except (ValueError, TypeError) as exc:
        raise ValueError("El CSV contiene valores de retorno no numéricos.") from exc

    df = df.dropna(how="all")
    if len(df) < 2:
        raise ValueError("El CSV debe contener al menos 2 filas de retornos válidos.")
    return df


def optimize_portfolio_markowitz(
    df: pd.DataFrame,
    risk_level: float,
    max_weight: float,
) -> dict[str, float]:
    """Calcula el portafolio óptimo de Markowitz con PyPortfolioOpt (riesgo = volatilidad anualizada)."""
    if risk_level < 0:
        raise ValueError("El parámetro 'risk_level' debe ser mayor o igual a 0.")
    if not (0 < max_weight <= 1.0):
        raise ValueError("El parámetro 'max_weight' debe estar en el rango (0, 1].")

    num_assets = df.shape[1]
    if num_assets == 0:
        raise ValueError("Se requiere al menos un activo para optimizar el portafolio.")
    if num_assets * max_weight < 1.0 - 1e-9:
        raise ValueError(
            f"No es factible alcanzar un peso total de 1.0 con {num_assets} activos "
            f"y max_weight={max_weight}."
        )

    mu = expected_returns.mean_historical_return(
        df, returns_data=True, compounding=False, frequency=TRADING_DAYS
    )
    cov_matrix = risk_models.sample_cov(
        df, returns_data=True, frequency=TRADING_DAYS
    )

    ef = EfficientFrontier(mu, cov_matrix, weight_bounds=(0.0, max_weight))
    ef.efficient_risk(target_volatility=risk_level)
    cleaned = ef.clean_weights(cutoff=1e-5, rounding=6)
    return {ticker: float(weight) for ticker, weight in cleaned.items()}


@functions_framework.http
def optimize_portfolio(request: Request):
    """Punto de entrada HTTP para la API de optimización de portafolios."""
    if request.method != "POST":
        return jsonify({"error": "Method not allowed"}), 405

    normalized_path = request.path.rstrip("/")
    if normalized_path not in ALLOWED_POST_PATHS:
        return jsonify({"error": "Not found"}), 404

    uploaded_file = request.files.get("file")
    if uploaded_file is None or uploaded_file.filename == "":
        return jsonify({"error": "El archivo 'file' es obligatorio (multipart/form-data)."}), 400

    try:
        risk_level = _parse_float_param(request.form, "risk_level")
        max_weight = _parse_float_param(request.form, "max_weight")

        df = _parse_csv(uploaded_file)

        optimal_portfolio = optimize_portfolio_markowitz(
            df=df,
            risk_level=risk_level,
            max_weight=max_weight,
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"optimal_portfolio": optimal_portfolio}), 200
