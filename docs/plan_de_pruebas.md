# Plan de pruebas

## 1. Qué se prueba

- Carga de CSV
- Preprocesado
- Separación en entrenamiento y test
- Creación de modelos
- Guardar y cargar modelos
- Visualizador
- Consola

## 2. Tipos de prueba

- **Automáticas (pytest):** comprueban las funciones del código. Se ejecutan con `python -m pytest` y en GitHub Actions.
- **Manuales:** se usa la aplicación (`python main.py`) con `data/Dataset_Prevision_Demanda.csv` siguiendo la tabla.

## 3. Casos de prueba manuales

| Nº | Qué se prueba | Pasos | Resultado esperado | Resultado | ¿Pasa? |
|----|---------------|-------|--------------------|-----------|--------|
| 1 | Cargar CSV correcto | Cargar CSV > elegir el dataset | Mensaje de éxito, vista previa y número de filas | Mensaje de éxito, 114048 filas y vista previa ([captura](img/pruebas/01_csv.png)) | Sí |
| 2 | Cargar archivo corrupto | Renombrar una imagen a `.csv` y cargarla | Mensaje de error y la app sigue abierta | «Formato de archivo inválido o archivo corrupto». La app sigue abierta ([captura](img/pruebas/02_corrupto.png)) | Sí |
| 3 | Crear modelo sin CSV | Abrir la app > Crear modelo | Pide cargar primero un CSV | «Primero tienes que cargar un archivo CSV» | Sí |
| 4 | Preprocesar valores vacíos | Borrar valores de Real, cargar y crear el modelo eliminando filas | Indica cuántos vacíos se trataron | Con 50 valores borrados: «Valores vacíos tratados: 50» y modelo creado | Sí |
| 5 | Letras en días de test | Escribir `abc` en Días de test > Crear modelo | Pide números enteros | «Los días de test y los retardos tienen que ser números enteros». Con `0` y `-3` pide que sean mayores que 0 ([captura](img/pruebas/05_letras.png)) | Sí |
| 6 | Separar sin datos suficientes | Días de test = `10000` > Crear modelo | Avisa de que no hay datos suficientes | «No hay suficientes datos para separar 10000 días de test» ([captura](img/pruebas/06_pocos_datos.png)). Con `999999999` no avisaba: ver fallo 1 | Sí, tras corregir el fallo 1 |
| 7 | Crear regresión lineal | Cargar dataset, columna Real > Crear modelo | Modelo creado con MAE y MAPE | Modelo creado: MAE 123,63 MW y MAPE 0,39 % ([captura](img/pruebas/07_regresion.png)) | Sí |
| 8 | Crear Holt-Winters | Igual, eligiendo Holt-Winters | Modelo creado con MAE y MAPE | Modelo creado: MAE 5004,57 MW y MAPE 15,15 % ([captura](img/pruebas/08_holtwinters.png)) | Sí |
| 9 | Guardar modelo | Guardar modelo | Se crea un archivo `.joblib` | Archivo `.joblib` creado con los dos modelos ([captura](img/pruebas/09_guardar.png)) | Sí |
| 10 | Cargar modelo | Visualizar demanda > Elegir modelo (el guardado) | Muestra el nombre del modelo | «Modelo cargado: Regresión lineal con retardos» ([captura](img/pruebas/10_cargado.png)) | Sí |
| 11 | Cargar modelo corrupto | Renombrar un `.txt` a `.joblib` y cargarlo | Error claro y la app sigue abierta | Avisa de que está corrupto o no es un modelo. Mantiene el modelo anterior ([captura](img/pruebas/11_modelo_falso.png)) | Sí |
| 12 | Visualizador: cuatro gráficas | Cargar CSV y modelo, recorrer las pestañas | Real, Programada, Prevista y las tres juntas | Se ven las cuatro ([captura](img/pruebas/12_las_tres.png)). La real quedaba tapada en «Las tres»: ver fallo 2 | Sí, tras corregir el fallo 2 |
| 13 | Visualizador: granularidad | Elegir 5 minutos, Hora, Día, Semana y Mes | La gráfica se redibuja agrupada | Se redibuja en las cuatro pestañas: 114048, 9504, 396, 57 y 13 puntos ([captura](img/pruebas/13_mes.png)) | Sí |
| 14 | Visualizador: columna que falta | Cargar un CSV sin `Programada` | Error que nombra la columna | «El archivo no tiene la columna 'Programada'» ([captura](img/pruebas/14_columna.png)) | Sí |
| 15 | Consola | `python main.py --consola`: cargar, separar y crear los dos modelos | Muestra métricas y descripción sin errores | Muestra métricas y descripción de los dos, y elige el de menor error | Sí |
| 16 | Consola: guardar un modelo y volver a cargarlo | `python main.py --consola`: crear y guardar un modelo, salir, abrir otra vez y cargarlo sin cargar datos | Muestra descripción, hiperparámetros y métricas | Los muestra con los dos modelos, y las métricas son las mismas que al guardar. Con un archivo falso avisa y deja probar otro | Sí |

## 4. Revisión de la ventana principal (HU #4)

Comprobada con los dos modelos, regresión lineal y Holt-Winters.

| Punto de la Definición de Terminado | Resultado |
|---|---|
| Se crea el modelo desde la ventana tras cargar, preprocesar y separar los datos | Cumple (casos 1, 4, 7 y 8) |
| El modelo se ajusta solo con los datos de entrenamiento | Cumple: 105408 filas de entrenamiento y 8640 de test, sin mezclarse |
| Gráfica con la curva de demanda predicha | Cumple: línea con lo predicho y puntos con lo real |
| Ventana con la descripción, el paso temporal y la variable observada | Cumple |
| Ventana con el método y sus hiperparámetros | Cumple |
| Ventana con la métrica general | Cumple: MAE, MAPE y RMSE de entrenamiento y de test |
| Investigación de la librería gráfica y ventana mínima | Cumple desde la práctica 4: `docs/investigacion_librerias_graficas.md` y `src/ui/ventana_minima.py` |

## 5. Fallos encontrados

| Nº | Fallo | Solución |
|---|---|---|
| 1 | Con un número de días enorme (`999999999`), la ventana no mostraba ningún aviso. En la consola, una ventana de test así (o de 5000 años) cerraba el programa | Se comprueba el tamaño antes de calcular la fecha y se avisa de que no hay datos suficientes |
| 2 | En la gráfica «Las tres», la demanda prevista tapaba la real cuando casi coinciden | La prevista se dibuja con línea discontinua |

Los dos están corregidos y tienen pruebas automáticas. Después del arreglo se repitieron los casos de la ventana (1 a 14), y todos pasaron.

## 6. Cómo se han ejecutado

- **Fecha:** 22/12/2026, en Windows con Python 3.13.
- **Casos 1 a 14:** en la aplicación real, manejada con un script que pulsa los botones, elige los archivos en los cuadros de Windows y captura las ventanas.
- **Casos 15 y 16:** en la consola real, con las respuestas escritas de antemano.

**Repaso a mano.** Una persona del equipo repite estos casos usando la aplicación:

| Caso | Quién | ¿Pasa? | Comentarios |
|---|---|---|---|
| 1 | Breogán Piñeiro | Sí | Carga el dataset (114048 filas), con vista previa y mensaje de éxito |
| 2 | Breogán Piñeiro | Sí | Imagen renombrada a `.csv`: avisa de archivo corrupto y la app sigue abierta |
| 7 | Breogán Piñeiro | Sí | MAE 123,63 MW y MAPE 0,39 % |
| 9 y 10 | Breogán Piñeiro | Sí | Se guarda `modelo_prueba.joblib` y, al abrir de nuevo la app, se carga en el visualizador |
| 12 y 13 | Breogán Piñeiro | Sí | Se ven las cuatro gráficas y la granularidad cambia de Hora a Semana |
| 16 | Breogán Piñeiro | Sí | En consola, al cargar muestra descripción, hiperparámetros y las mismas métricas que al crear el modelo |
