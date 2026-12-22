# Portfolio Optimizer API

API para la optimización de portafolios de inversión construida en **Python** con **Google Cloud Functions (GCP)**.

## Método de optimización

Se utiliza el modelo de Markowitz (Media-Varianza) con métrica de riesgo volatilidad anualizada (vol) y criterio de optimalidad de maximización del retorno esperado sujeto a volatilidad máxima.


Formulación del problema:

$$
\max_{w} w^T \mu
$$

Sujeto a las restricciones:

- **Volatilidad anualizada máxima:** $\sqrt{w^T \Sigma w} \le$ `risk_level`
- **Totalmente invertido:** $\sum_{i=1}^{N} w_i = 1$
- **Solo posiciones largas y peso máximo por activo:** $0 \le w_i \le$ `max_weight`

El método fue elegido por su simplicidad y eficiencia ya que al ser una frontera convexa permite encontrar el óptimo global con un bajo costo computacional. Además, permite incorporar restricciones de manera sencilla y es uno de los métodos más utilizados en la industria financiera para la optimización de portafolios.
