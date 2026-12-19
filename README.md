# P4-ENSO-GrupoM

Sistema de predicción de demanda eléctrica para Red Eléctrica de España (REE), desarrollado con **Scrum** en la práctica 4 de Ingeniería de Software (Grado en IA, USC, curso 2026-2027).

## Propósito del proyecto

Aplicación de escritorio en Python con interfaz gráfica que permite:

- Cargar datos de demanda eléctrica desde archivos CSV.
- Crear, entrenar y evaluar modelos de predicción de series temporales.
- Visualizar la demanda predicha frente a la real, junto con la descripción, los hiperparámetros y la métrica de error de cada modelo.
- Guardar y cargar modelos, reentrenarlos con datos nuevos y obtener un modelo optimizado.

> Este README se irá ampliando durante el desarrollo con la guía de instalación y el manual de usuario.

## Equipo (Grupo M)

- Jordi - Scrum Master, integración y documentación
- Sergio - modelos
- Xabi - Interfaz gráfica
- Breogan - administrador de datos

Product Owner: profesor de la asignatura. La gestión del proyecto (backlog, sprints y tareas) se lleva en Taiga.

## Estructura del repositorio

```
.
├── main.py              # Punto de entrada: python main.py
├── src/
│   ├── data/                 # Datos: carga (loader), preprocesado, selección y separación (splitter)
│   ├── modelo_regresion.py   # Modelo 1: regresión lineal con retardos (scikit-learn)
│   ├── modelo_holtwinters.py # Modelo 2: Holt-Winters (statsmodels)
│   ├── interfaz.py           # Interfaz gráfica (Tkinter)
│   └── ui/                   # Menús de consola (datos, separación y modelos) y ventana mínima
├── data/                # Datasets de demanda (CSV)
├── tests/               # Pruebas
├── docs/                # Documentación del proyecto
├── .github/workflows/   # Flujos de trabajo de GitHub Actions
├── requirements.txt     # Dependencias de Python
└── README.md
```

## Cómo ejecutar

Requisitos: Python 3.10 o superior.

```
pip install -r requirements.txt
python main.py
```

`python main.py` abre la **interfaz gráfica**:

1. **Cargar CSV**: elige `data/Dataset_Prevision_Demanda.csv`. Se muestra una vista previa.
2. Elige la **columna de fecha** (`Hora`) y la **columna a predecir** (`Real`), los **días de test**, el **número de retardos**, cómo tratar los **valores vacíos** (eliminar, media o mediana) y el **modelo** (regresión lineal con retardos o Holt-Winters).
3. **Crear modelo**: entrena con el conjunto de entrenamiento y avisa si ha ido bien o si hay un error.
4. **Ver descripción** (paso temporal, variable observada, método e hiperparámetros), **Ver métricas** (MAE, MAPE y RMSE de entrenamiento y test) y **Ver gráfica** (curva predicha y puntos reales del test).

También se puede usar por consola con `python main.py --consola`. En ese caso, responde a las preguntas así:

- Ruta del CSV: `data/Dataset_Prevision_Demanda.csv`
- Columna de fecha: `Hora`
- Columna de demanda real: `Real`

## Documentación

- [Investigación de librerías gráficas](docs/investigacion_librerias_graficas.md): comparación de Tkinter, PyQt, Kivy y CustomTkinter, y por qué elegimos Tkinter.
- [Investigación de librerías de modelos](docs/investigacion_librerias_modelos.md): comparación de scikit-learn, statsmodels, Prophet y TensorFlow, los dos modelos implementados y sus resultados.

## Flujo de trabajo con Git

**Ramas**

- `main`: solo versiones estables, al final de cada sprint.
- `develop`: rama de integración donde se une el trabajo de todos.
- `feature/<nombre-tarea>`: una rama por tarea, creada desde `develop`. Ejemplo: `feature/carga-csv`.

**Pasos para cada tarea**

1. Actualizar `develop`: `git checkout develop` y `git pull`.
2. Crear la rama: `git checkout -b feature/<nombre-tarea>`.
3. Hacer commits pequeños siguiendo la convención de abajo.
4. Subir la rama: `git push -u origin feature/<nombre-tarea>`.
5. Abrir un pull request en GitHub hacia `develop`.
6. Otro miembro del equipo revisa el pull request antes de hacer el merge.

**Convención de commits**

Formato: `tipo: descripción breve en minúsculas`

| Tipo | Uso |
|---|---|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de un error |
| `docs` | Documentación |
| `refactor` | Cambio de código sin cambiar su comportamiento |
| `test` | Pruebas |
| `chore` | Configuración, dependencias y otras tareas |

Ejemplo: `feat: carga de datos desde CSV`
