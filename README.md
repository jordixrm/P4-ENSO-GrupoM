# P4-ENSO-GrupoM

[![Pruebas](https://github.com/jordixrm/P4-ENSO-GrupoM/actions/workflows/ci.yml/badge.svg)](https://github.com/jordixrm/P4-ENSO-GrupoM/actions/workflows/ci.yml)

Sistema de predicción de demanda eléctrica para Red Eléctrica de España (REE), desarrollado con **Scrum** en las prácticas 4 y 5 de Ingeniería de Software (Grado en IA, USC, curso 2026-2027).

## Propósito del proyecto

Aplicación de escritorio en Python con interfaz gráfica que permite:

- Cargar datos de demanda eléctrica desde archivos CSV.
- Crear, entrenar y evaluar modelos de predicción de series temporales.
- Visualizar la demanda predicha frente a la real, junto con la descripción, los hiperparámetros y la métrica de error de cada modelo.
- Guardar los modelos en un archivo y volver a cargarlos.
- Comparar la demanda real, la programada y la prevista por un modelo.

Queda pendiente en el backlog el optimizador de modelos (historia #6).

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
│   ├── modelos.py            # Reconoce de qué tipo es un modelo entrenado
│   ├── persistencia.py       # Guardar y cargar modelos (.joblib)
│   ├── prediccion.py         # Curva prevista para toda una ventana temporal
│   ├── visualizador.py       # Carga y agrupación de los datos de demanda
│   ├── interfaz.py           # Ventana principal (Tkinter)
│   └── ui/                   # Visualizador de demanda, menús de consola y ventana mínima
├── data/                # Datasets de demanda (CSV)
├── tests/               # Pruebas automáticas (pytest)
├── docs/                # Documentación del proyecto
├── .github/workflows/   # Flujos de trabajo de GitHub Actions
├── pytest.ini           # Configuración de las pruebas
├── requirements.txt     # Dependencias de Python
└── README.md
```

## Guía de instalación

Requisitos: Python 3.10 o superior (Tkinter viene incluido con Python).

1. Clonar el repositorio:
   ```
   git clone https://github.com/jordixrm/P4-ENSO-GrupoM.git
   cd P4-ENSO-GrupoM
   ```
2. Instalar las dependencias:
   ```
   pip install -r requirements.txt
   ```
3. Ejecutar la aplicación desde la raíz del repositorio:
   ```
   python main.py
   ```

## Manual de usuario

### 1. Cargar los datos

Pulsa **Cargar CSV** y elige un archivo, por ejemplo `data/Dataset_Prevision_Demanda.csv`. La aplicación detecta el separador, muestra el nombre del archivo con su número de filas y una vista previa de las primeras filas. Después elige la **columna de fecha** (`Hora`) y la **columna a predecir** (`Real`).

![Ventana principal con el CSV cargado](docs/img/04_csv_cargado.png)

### 2. Configurar y crear el modelo

- **Días de test**: los últimos días de la serie que se reservan para evaluar el modelo. El resto se usa para entrenar, sin mezclar el orden temporal.
- **Número de retardos**: cuántos valores anteriores usa la regresión lineal (12 = la última hora).
- **Valores vacíos**: eliminar las filas o rellenarlas con la media o la mediana de una ventana de 6 valores.
- **Modelo**: regresión lineal con retardos o Holt-Winters.

Pulsa **Crear modelo**. El modelo se entrena solo con el conjunto de entrenamiento y aparece un mensaje con el resultado:

![Modelo creado correctamente](docs/img/05_regresion_modelo_creado.png)

Debajo del botón se muestra el error del modelo en el test y se activan los botones de información:

![Ventana principal con el modelo creado](docs/img/06_regresion_ventana_principal.png)

### 3. Ver la información del modelo

**Ver descripción**: paso temporal, variable observada, método e hiperparámetros.

![Descripción de la regresión lineal](docs/img/07_regresion_descripcion.png)
![Descripción de Holt-Winters](docs/img/07_holtwinters_descripcion.png)

**Ver métricas**: MAE, MAPE y RMSE con los datos de entrenamiento y de test.

![Métricas del modelo](docs/img/08_regresion_metricas.png)

**Ver gráfica**: la curva de demanda predicha (línea roja) y la demanda real (puntos azules) del periodo de test. La barra inferior permite hacer zoom y guardar la imagen.

![Gráfica de la regresión lineal](docs/img/09_regresion_grafica.png)
![Gráfica de Holt-Winters](docs/img/09_holtwinters_grafica.png)

### 4. Guardar el modelo

Pulsa **Guardar modelo** y elige dónde. Se crea un archivo `.joblib` con el modelo, su nombre y sus métricas, que se puede cargar después en el visualizador o en la consola.

> Carga solo archivos `.joblib` creados con esta aplicación: abrir uno de otro origen puede ejecutar código.

### 5. Visualizador de demanda

Pulsa **Visualizar demanda**. Se abre otra ventana con el modelo que acabas de crear ya elegido, si lo hay.

1. Pulsa **Cargar CSV** y elige un archivo con las columnas `Hora`, `Real` y `Programada`, como `data/Dataset_Prevision_Demanda.csv`.
2. Si quieres usar otro modelo, pulsa **Elegir modelo** y abre uno guardado.
3. Cambia de pestaña para ver la demanda **Real**, la **Programada**, la **Prevista** por el modelo o **Las tres** juntas.
4. En cada pestaña, elige la **granularidad**: 5 minutos, hora, día, semana o mes.

![Las tres curvas de demanda](docs/img/11_visualizador_las_tres.png)
![Demanda prevista por el modelo](docs/img/12_visualizador_prevista.png)

### 6. Mensajes de error

La aplicación avisa cuando algo no es correcto, por ejemplo si se intenta crear el modelo sin cargar un CSV o si no hay datos suficientes para el periodo de test elegido:

![Error sin CSV](docs/img/02_error_sin_csv.png)
![Error por falta de datos](docs/img/10_error_pocos_datos.png)

### Uso por consola

También se puede usar por consola con `python main.py --consola`. El menú principal permite:

1. **Cargar datos (CSV)**: carga, preprocesado y separación en entrenamiento y test.
2. **Crear modelo**: regresión lineal, Holt-Winters o los dos. Si se crean los dos, se queda seleccionado el de menor error.
3. **Guardar modelo**: lo guarda en un archivo `.joblib` junto con su nombre y sus métricas.
4. **Cargar modelo**: abre un modelo guardado, sin necesidad de cargar datos, y muestra su descripción, sus hiperparámetros y sus métricas.

Para cargar los datos del proyecto, responde a las preguntas así:

- Ruta del CSV: `data/Dataset_Prevision_Demanda.csv`
- Columna de fecha: `Hora`
- Columna de demanda real: `Real`

## Pruebas e integración continua

Para ejecutar las pruebas automáticas:

```
pip install pytest pytest-cov
python -m pytest
```

GitHub Actions las ejecuta también con cada push y cada pull request a `main` y a `develop`. El resultado aparece en el propio pull request y en la [pestaña Actions](https://github.com/jordixrm/P4-ENSO-GrupoM/actions). Las pruebas manuales y sus resultados están en el [plan de pruebas](docs/plan_de_pruebas.md).

## Documentación

- [Notas técnicas](docs/notas_tecnicas.md): organización del código, cómo añadir modelos y pruebas, y limitaciones conocidas.
- [Plan de pruebas](docs/plan_de_pruebas.md): casos de prueba manuales y resultados.
- [Comparativa de pickle y joblib](docs/pickle_vs_joblib.md): cómo se guardan los modelos y por qué elegimos joblib.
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
6. Esperar a que las pruebas salgan en verde. Otro miembro del equipo revisa el pull request antes de hacer el merge.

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
