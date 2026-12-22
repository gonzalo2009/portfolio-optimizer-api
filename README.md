# Portfolio Optimizer API

API para la optimización de portafolios de inversión construida en **Python** con **Google Cloud Functions (GCP)**.

## Estructura del proyecto

```text
portfolio-optimizer-api/
├── main.py              # Punto de entrada HTTP de la Cloud Function
├── optimizer/
│   ├── __init__.py
│   └── service.py       # Lógica de optimización de portafolios (dummy por ahora)
├── requirements.txt     # Dependencias de Python
├── .gcloudignore        # Archivos excluidos del despliegue en GCP
├── .gitignore
└── README.md
```

## Contrato de la API

### `POST /optimize-portfolio` (o `POST /`)

- **Formato:** `multipart/form-data`
- **Parámetros:**
  - `file`: archivo CSV con retornos diarios (primera columna = fecha, encabezados siguientes = tickers).
  - `risk_level` (`float`): nivel máximo de riesgo permitido (`>= 0`).
  - `max_weight` (`float`): peso máximo permitido por activo (`(0, 1]`).

**Respuesta (`200 OK`):**

```json
{
  "optimal_portfolio": {
    "SPY US Equity": 0.083333,
    "FTEC US Equity": 0.083333
  }
}
```

## Ejecución local

1. Crea y activa un entorno virtual:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Instala las dependencias:
   ```powershell
   pip install -r requirements.txt
   ```

3. Levanta el servidor local con `functions-framework`:
   ```powershell
   functions-framework --target=optimize_portfolio --debug
   ```

4. Prueba el endpoint con `curl`:
   ```bash
   curl -X POST http://localhost:8080/optimize-portfolio \
     -F "file=@returns.csv" \
     -F "risk_level=1.0" \
     -F "max_weight=0.15"
   ```
