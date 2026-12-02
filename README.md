# Bank Marketing | Grupo 12
Universidad San Sebastián · Introducción a la Ciencia de Datos · Solemne III

Ignacio Farías y Diego Orellana. Profesor Mauricio Sepúlveda.

El proyecto apoya al jefe de campañas de un banco en la priorización de clientes para depósitos a plazo. Se usa exclusivamente `bank-full.csv` de UCI (https://doi.org/10.24432/C5K306), semilla 12. No se usan datos de la campaña actual que puedan revelar información posterior a la decisión. El score no es una probabilidad calibrada.

## Ejecutar en Windows o macOS/Linux
1. Descomprime el proyecto y abre una terminal en la carpeta que contiene `app.py`. Se recomienda Python 3.12 o 3.13.
2. Crea un entorno: `python -m venv .venv`. Actívalo con `.venv\Scripts\activate` (Windows CMD) o `source .venv/bin/activate` (macOS/Linux).
3. Instala: `pip install -r requirements.txt`.
4. Ejecuta: `streamlit run app.py` y abre la dirección local que indica la terminal.

No es necesario entrenar para abrir el dashboard: los archivos de `artifacts/` ya se generaron en el cuaderno. No borres `features.py`, porque el pipeline depende de él.

## Reproducir el análisis
Desde la carpeta raíz: `jupyter nbconvert --to notebook --execute --inplace Grupo12_Solemne3_BankMarketing.ipynb`. También puedes abrir el cuaderno y ejecutar todas las celdas. Los resultados y el pipeline se regeneran en `artifacts/`. La numeración de celda es la posición física en el cuaderno, incluidos los textos Markdown.

## Publicar en Streamlit Community Cloud
1. Crea un repositorio público en GitHub y sube `app.py`, `features.py`, `requirements.txt`, `README.md` y todos los archivos de `artifacts/`. Para entregar también la evidencia reproducible, sube el cuaderno y `bank-full.csv`. No subas `.venv` ni `__pycache__`.
2. En https://share.streamlit.io/ inicia sesión, elige crear una aplicación y selecciona el repositorio, rama `main` y archivo `app.py`. En opciones avanzadas selecciona Python 3.12 o 3.13.
3. Despliega. Abre la URL en una ventana de incógnito sin sesión iniciada. Verifica gráficos, controles y predicción válida/inválida. Pega la URL y el repositorio en la portada del informe y mantenlos públicos hasta que se publiquen las notas.

## Uso y comprobaciones
La primera sección muestra las métricas fijas de prueba. Los filtros de edad y ocupación y el corte modifican solamente la exploración, no el entrenamiento. En Predicción se puede usar el formulario o descargar el ejemplo CSV y subirlo. Para comprobar errores, elimina una columna del ejemplo o cambia `age` por texto. No se necesita `duration`, ni la etiqueta `y`. Los valores permitidos corresponden a categorías y rangos observados en entrenamiento. Los datos nuevos fuera de rango requieren revisión y no se puntúan silenciosamente.

## Evidencia y límites
Cuaderno: celdas 4–6 (calidad y EDA), 8–9 (preparación), 11–12 (validación, ablación e importancia), 14–15 (prueba y exportación). El modelo no demuestra causalidad ni puede asegurar el éxito de una campaña nueva. Se requiere validar con datos recientes, revisar equidad y calibración, y ejecutar un piloto. El pipeline fue probado al guardarse y recargarse. La interfaz Streamlit debe probarse tras instalar las dependencias; no se pudo instalar Streamlit en el entorno de generación por falta de acceso a PyPI.

Fuentes: Moro, S., Laureano, R. y Cortez, P. (2011), Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology, ESM 2011, 117–121. Chapman et al. (2000), CRISP-DM 1.0: Step-by-step data mining guide.

Uso de IA: ChatGPT (02-12-2026) apoyó programación, atributos, revisión y borrador del informe. El grupo debe revisar y confirmar las contribuciones reales antes de entregar.

Prueba adicional: `python verificar.py` comprueba las métricas exportadas, el pipeline, entradas válidas/inválidas y la lógica de umbrales. `Guion_presentacion.md` propone un reparto para la grabación.
