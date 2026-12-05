# Red Neuronal Evolutiva
Este proyecto tiene por objetivo demostrar las capacidades del machine learning y de las redes neuronales para automatizar tareas. Este programa está dirigido a un público al que le cuesta visualizar el funcionamiento de las mismas y su utilidad.

El proyecto consta de dos partes:

La primera es un videojuego de tipo flappy bird totalmente funcional, el cual puede ser jugado por el usuario mediante entradas básicas. Se ejecuta con el archivo `main.py`.

La segunda es el mismo videojuego, pero controlado por una red neuronal evolutiva. Se ejecuta con el archivo `main_nn.py`.

## Librerías y dependencias
Para ejecutar el proyecto necesitas Python y las siguientes librerías.

### Librerías que debes instalar

- **Pygame:** gestión del videojuego y sus físicas.
  Documentación: https://www.pygame.org/docs/

    **Nota:** Pygame aún no tiene soporte para las últimas versiones de python, consulta los requisitos de versión en la documentación.

- **NumPy:** operaciones con matrices y arreglos numéricos.
  Documentación: https://numpy.org/doc/stable/

- **TensorFlow:** desarrollo y ejecución de la red neuronal.
  Documentación: https://www.tensorflow.org/learn
  Guía de instalación: https://www.tensorflow.org/install

  **Nota:** TensorFlow no es compatible con todas las versiones de Python. Antes de instalarlo, consulta los requisitos de la versión actual en la guía oficial. La guía de instalación con pip indica compatibilidad con Python 3.10 a 3.13 para la versión documentada actualmente.

### Módulos incluidos en Python

Los siguientes módulos forman parte de la biblioteca estándar de Python. **No necesitas instalarlos con pip**.

- **math:** funciones y constantes matemáticas.
  Documentación: https://docs.python.org/3/library/math.html

- **random:** generación de números y selecciones pseudoaleatorias.
  Documentación: https://docs.python.org/3/library/random.html

- **copy:** creación de copias profundas de objetos.
  Documentación: https://docs.python.org/3/library/copy.html

- **os:** manejo de rutas y archivos.
  Documentación: https://docs.python.org/3/library/os.html

## Cómo ejecutar el proyecto
Las siguientes instrucciones son para Windows con PowerShell.

1. Clona el repositorio y entra en su carpeta:
   ```powershell
   git clone https://github.com/SANFERNANDO27/Proyecto_Fundamentos_Programaci-n_Red_Neuronal.git
   cd Proyecto_Fundamentos_Programaci-n_Red_Neuronal
   ```
2. Crea y activa un entorno virtual (recomendamos tener instalada la versión 3.13 de python https://www.python.org/downloads/):
   ```powershell
   py -3.13 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Instala las dependencias:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install pygame numpy tensorflow
   ```
   **Nota:** si en este paso recibes un error, es casi seguro que está relacionado con tu versión de Python. En caso de ser así, recomendamos utilizar la versión 3.13.

4. Desde la carpeta raíz del proyecto, ejecuta una de las dos versiones:
   ```powershell
   python main.py
   ```
   ```powershell
   python main_nn.py
   ```

### Controles
- **`main.py`:** el clic izquierdo inicia la partida y hace saltar al pájaro. Al perder, usa el botón de reinicio.
- **`main_nn.py`:** haz clic para iniciar. Las generaciones se reinician solas. Al cerrar la ventana se guarda el mejor modelo en `neural_network/best_model.keras`.

## Funcionamiento del videojuego

El videojuego tipo flappy bird utiliza la librería Pygame, la cual permite crear videojuegos sencillos con el lenguaje de programación Python.

El algoritmo principal del videojuego puede describirse mediante este pseudocódigo:

**Entradas**
clicPresionado, colisionDetectada, obstaculoSuperado (todas de tipo booleano)
```
1. DEFINIR puntaje = 0
2. MIENTRAS pajaro ESTE vivo:
    2.1 SI clicPresionado:
        2.1.1 ACCION saltar
    2.2 DE LO CONTRARIO:
        2.2.1 ACCION caer
    2.3 SI obstaculoSuperado:
        2.3.1 puntaje = puntaje + 1
    2.4 SI colisionDetectada:
        2.4.1 ACCION destruirPajaro
```
**Salidas**
puntaje -> entero

## Funcionamiento de la red neuronal
La red neuronal utiliza la librería Keras y TensorFlow. Tiene 5 entradas, 2 capas ocultas de 8 neuronas con activación ReLu y 1 salida con activación sigmoide. Para entrenarla utilizamos un proceso evolutivo: varios candidatos juegan, se selecciona al mejor, se mutan copias de sus pesos y se repite el proceso.

### Red neuronal

**Entradas**
posicionYPajaro, velocidadYPajaro, distanciaXObstaculo, posicionYApertura, distanciaYApertura (todas de tipo float)
```
1. NORMALIZAR las cinco entradas
2. prediccion = PROCESAR redNeuronal(entradas)
3. SI prediccion >= 0.5 Y pajaro ESTA cayendo:
    3.1 ACCION saltar
4. DE LO CONTRARIO:
    4.1 ACCION caer
```
**Salidas**
prediccion -> decimal entre 0 y 1

### Proceso evolutivo
La aptitud (fitness) de cada pájaro se calcula así:

`fitness = 100 * puntaje + 0.1 * fotogramasVivo + 10 / (1 + menorDistanciaYApertura)`

```
1. SI existe un modelo guardado:
    1.1 CARGAR mejorRedNeuronal
    1.2 CREAR 10 pájaros con copias de mejorRedNeuronal
        (1 sin cambios y 9 mutadas)
2. DE LO CONTRARIO:
    2.1 CREAR 10 pájaros con redes aleatorias
3. DEFINIR mejorFitness = 0
4. MIENTRAS la ventana ESTE abierta:
    4.1 REPETIR POR CADA pajaro:
        4.1.1 PROCESAR controlarPajaro
        4.1.2 SI pajaro.fitness > mejorFitness:
            4.1.2.1 mejorFitness = pajaro.fitness
            4.1.2.2 mejorRedNeuronal = pajaro.redNeuronal
    4.2 SI no quedan pájaros:
        4.2.1 CREAR 10 pájaros con copias de mejorRedNeuronal
              (2 sin cambios y 8 mutadas)
5. GUARDAR mejorRedNeuronal