# entorno-local Specification

## Purpose

Permite desarrollar y probar la base de datos y la API del asistente en la máquina del equipo, con la misma versión de PostgreSQL, los mismos usuarios y la misma configuración que en AWS, sin gastar créditos.

## Requirements

### Requirement: Base de datos local equivalente a RDS
El entorno local SHALL levantar PostgreSQL con la misma versión mayor que RDS (17) y la extensión pgvector disponible. Sus datos SHALL persistir entre reinicios en un volumen con nombre, y el puerto SHALL publicarse solo en la interfaz local.

#### Scenario: Versión y extensión
- **WHEN** se levanta el entorno y se consulta la versión del servidor y las extensiones disponibles
- **THEN** la versión mayor es 17 y la extensión `vector` está disponible

#### Scenario: Datos persistentes
- **WHEN** se baja el entorno sin pedir reinicio y se vuelve a levantar
- **THEN** las tablas y los datos creados antes siguen presentes

#### Scenario: Puerto solo local
- **WHEN** otra máquina de la red intenta conectarse al puerto de la base
- **THEN** la conexión no se establece, porque el puerto solo escucha en `127.0.0.1`

### Requirement: Salud de la base antes de la API
El entorno SHALL comprobar que la base acepta conexiones antes de iniciar la API o la inicialización.

#### Scenario: Arranque ordenado
- **WHEN** se levanta todo el entorno desde cero
- **THEN** la API arranca solo después de que la base responde sana

### Requirement: API construida desde el backend
El entorno SHALL construir la imagen de la API desde el `Dockerfile` de `backend/` y exponerla en un puerto local. Si el `Dockerfile` aún no existe, SHALL poder levantar solo la base sin fallar.

#### Scenario: Backend disponible
- **WHEN** existe `backend/Dockerfile` y se levanta el entorno completo
- **THEN** la API queda escuchando en el puerto local configurado y conectada a la base

#### Scenario: Backend todavía sin Dockerfile
- **WHEN** no existe `backend/Dockerfile` y se levanta el entorno
- **THEN** la base se levanta, la API no se construye y el comando explica que falta el `Dockerfile` del backend

### Requirement: Configuración por archivo de entorno
El entorno SHALL leer la configuración de un archivo `.env` local no versionado, con las mismas claves que en AWS salen de SSM Parameter Store. SHALL incluir un `.env.example` versionado sin secretos reales.

#### Scenario: Claves equivalentes a SSM
- **WHEN** se compara `.env.example` con los parámetros de SSM del proyecto
- **THEN** existen las claves de las contraseñas de `admin`, `carga`, `app` y `sql_lector`, `OPENAI_API_KEY`, `ROUTER_MODEL`, `SQL_MODEL`, `ANSWER_MODEL` y el origen permitido para CORS

#### Scenario: Falta el archivo de entorno
- **WHEN** se intenta levantar el entorno sin `.env`
- **THEN** el comando se detiene e indica que se copie `.env.example` a `.env` y se completen los valores

#### Scenario: Sin secretos versionados
- **WHEN** se revisa `.env.example`
- **THEN** no contiene ninguna API key ni contraseña real, solo marcadores

### Requirement: Inicialización equivalente a AWS
La inicialización local SHALL crear la base `romantex`, la extensión `vector`, los esquemas `negocio`, `rag`, `diccionario_datos` y `chat`, y los usuarios `carga`, `app` y `sql_lector`, SHALL dar acceso a los esquemas según `db.md` §5.2 (`app` a los cuatro y `sql_lector` solo a `negocio`; los permisos por tabla son del backend) y SHALL quitar los permisos de `public` a `PUBLIC`, igual que la tarea de inicialización de AWS. SHALL poder ejecutarse más de una vez sin errores.

#### Scenario: Primera inicialización
- **WHEN** se inicializa una base vacía
- **THEN** existen la base `romantex`, los cuatro esquemas y los tres usuarios, y `PUBLIC` no puede crear objetos en `public`

#### Scenario: Acceso a los esquemas
- **WHEN** se inicializa una base vacía
- **THEN** `app` puede usar los cuatro esquemas, `sql_lector` solo `negocio`, y ninguno puede crear objetos en ellos

#### Scenario: Inicialización repetida
- **WHEN** se inicializa una base ya inicializada
- **THEN** termina sin errores y sin duplicar objetos

### Requirement: SQL del backend como fuente única
La inicialización SHALL ejecutar en orden numérico los archivos SQL de `backend/db/`, que son dueños de las tablas, permisos y datos según `db.md`. El entorno local no SHALL duplicar ese SQL.

#### Scenario: Archivos del backend presentes
- **WHEN** `backend/db/` tiene archivos `NN-*.sql`
- **THEN** se ejecutan en orden numérico con el usuario que cada archivo indica, y un error detiene la inicialización mostrando el archivo que falló

#### Scenario: Archivos del backend ausentes
- **WHEN** `backend/db/` no existe o está vacío
- **THEN** la inicialización crea solo la base, los esquemas y los usuarios, avisa que faltan las tablas del backend y termina sin error

### Requirement: Comandos de operación
El entorno SHALL ofrecer comandos para levantar, bajar, inicializar, reiniciar desde cero, abrir una consola SQL con un usuario elegido, ver los registros y mostrar el estado.

#### Scenario: Reinicio desde cero
- **WHEN** se pide el reinicio
- **THEN** el comando pide confirmación y solo entonces borra el volumen de datos y vuelve a inicializar

#### Scenario: Consola con un usuario
- **WHEN** se abre la consola SQL con el usuario `sql_lector`
- **THEN** la sesión queda conectada como `sql_lector` a la base `romantex`

#### Scenario: Estado
- **WHEN** se pide el estado
- **THEN** se muestra si la base y la API están corriendo, si la base está sana y en qué puertos escuchan
