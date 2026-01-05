*Sistema Semántico para la Gestión de Sostenible de Inventarios de Productos Alimentarios Perecederos en PYMEs*



**Ejecutable del proyecto**



**1. Introducción**



Este repositorio contiene el entorno completo necesario para la ejecución y demostración práctica del Trabajo de Fin de Grado titulado “Sistema Semántico para la Gestión de Sostenible de Inventarios de Productos Alimentarios Perecederos en PYMEs”.



El objetivo de este entorno es facilitar la reproducibilidad, automatización y portabilidad del sistema desarrollado, permitiendo desplegar de forma sencilla un servidor semántico basado en Apache Jena Fuseki, cargar una ontología y datos RDF, ejecutar consultas SPARQL y visualizar los resultados mediante un panel interactivo desarrollado con Streamlit.





**2. Requisitos previos**



Para garantizar el correcto despliegue del entorno, es necesario tener en cuenta las siguientes consideraciones:



* El script de despliegue debe ejecutarse con privilegios de administrador, ya que algunas dependencias (como Java y Python) se instalan a nivel de sistema.



* El entorno ha sido probado en Windows 10 y Windows 11.



* No es necesaria ninguna configuración manual previa del sistema.





**3. Preparación del entorno**



Descargar el repositorio completo desde GitHub.



Copiar la carpeta ejecutable\_proyecto directamente en la raíz del disco:



C:\\ejecutable\_proyecto



⚠️ Es importante respetar esta ubicación, ya que los scripts están configurados para trabajar desde esta ruta para simplificar el despliegue y evitar problemas de permisos o rutas relativas.





**4. Estructura del proyecto**



La estructura del directorio es la siguiente:



ejecutable\_proyecto/

│

├─ setup\_entorno.ps1

├─ README.md

│

├─ ontology/

│   └─ inventario\_final\_TFG.owl

│

├─ rdf/

│   └─ inventario\_data\_new.ttl

│

├─ sparql/

│   └─ productos\_caducan\_7\_dias.sparql

│

├─ dashboard/

│   └─ app.py

│

├─ instaladores/

│   ├─ java17/

│   ├─ python/

│   └─ fuseki/

│       └─ apache-jena-fuseki-5.5.0/

│

└─ logs/





**5. Proceso de ejecución del entorno**



El despliegue del entorno se ha automatizado mediante un script, con el objetivo de minimizar la intervención manual del usuario y garantizar la correcta configuración del sistema.



**5.1 Ejecución del script**



    1.Acceder a la carpeta:



    C:\\ejecutable\_proyecto



    2.Ejecutar el archivo:

 

    setup\_entorno.bat



haciendo clic derecho → “Ejecutar como administrador”.



Este archivo actúa como punto de entrada único al sistema y lanza el script principal en PowerShell, gestionando automáticamente las políticas de ejecución.



**5.2 Verificación e instalación de dependencias**



Durante la ejecución del script se realizan las siguientes acciones de forma secuencial:



1. Verificación e instalación de Java 17



* Se instala OpenJDK 17 en caso de no encontrarse previamente en el sistema.



* El script localiza dinámicamente la JVM instalada, sin depender de variables de entorno globales, garantizando robustez y portabilidad.



2\. Verificación e instalación de Python



* Se comprueba la existencia de Python en el sistema.



* En caso necesario, se instala automáticamente desde los instaladores incluidos en el proyecto.



3\. Instalación de dependencias Python



El framework Streamlit se instala automáticamente mediante pip si no se encuentra disponible.



**5.3 Arranque del servidor semántico**



Una vez verificadas las dependencias:



Se inicia Apache Jena Fuseki 5.5 en el puerto 3030.



El script espera hasta que el servicio esté disponible en:



http://localhost:3030



**5.4 Creación del dataset semántico**



El script crea automáticamente el dataset:



Nombre: inventario\_sostenible\_TFG



Tipo: TDB2 persistente



Este dataset se crea únicamente si no existe previamente, garantizando la persistencia de los datos entre ejecuciones.



**5.5 Carga de la ontología y los datos RDF**



A continuación, se cargan de forma automática:



La ontología OWL del dominio del inventario sostenible.



Los datos RDF en formato Turtle.



Este proceso se realiza utilizando la API REST oficial de Fuseki, sin intervención manual.



**5.6 Ejecución de consulta SPARQL**



Se ejecuta la consulta SPARQL almacenada en:



sparql/productos\_caducan\_7\_dias.sparql



**5.7 Lanzamiento del panel visual**



Finalmente, se inicia el panel de visualización desarrollado con Streamlit:



http://localhost:8501



Este panel permite interactuar visualmente con los datos semánticos y observar los resultados de las consultas de forma intuitiva.





**6. Consideraciones finales**



El entorno ha sido diseñado siguiendo principios de:



Reproducibilidad



Automatización



Portabilidad



Operatibilidad



Este enfoque facilita tanto la evaluación del proyecto como su posible reutilización en pequeña empresa o medianas empresas.

