Sistema de Subastas "SubastaOnline"

Datos académicos

- Carrera: Técnico Universitario en Programación
- Cátedra: Programación IV
- Profesor: Goya, Juan Manuel
- Alumno: Ayala, Ramón Ariel

Introducción

- SubastaOnline es una plataforma de subastas donde los usuarios pueden ver artículos y realizar pujas monetarias.
- El backend expone una API REST protegida con JWT y emite actualizaciones en tiempo real mediante WebSockets.
- El frontend (HTML/JS puro) permite probar todo el flujo: Login → Ver Subasta → Pujar → Ver actualización automática.

Herramientas utilizadas

- Django y Django REST Framework para la API.
- SimpleJWT para autenticación con tokens.
- Django Channels + Redis para tiempo real (WebSockets).

Estructura de carpetas

- `backend/` Proyecto Django completo
  - `subastaonline/` configuración general (`settings.py`, `asgi.py`, `urls.py`)
  - `subastas/` lógica de la app (modelos, serializers, views, consumers, routing, urls)
  - `manage.py` utilidades de Django
  - `requirements.txt` dependencias del backend
- `frontend/` Cliente web
  - `login.html` formulario de ingreso y obtención de token
  - `subasta.html` visualización de la subasta y pujas
  - `app.js` lógica de login, puja y conexión WebSocket

Requisitos previos

- Python 3.x
- Redis en `127.0.0.1:6379` (local o vía Docker)
- Navegador web (usar URLs del servidor Django)
- Opcional: Node.js para probar WebSocket con `wscat`

Instalación y ejecución (comandos)

- Crear entorno y activar

  - Git Bash:
    ```bash
    python -m venv .venv
    source .venv/Scripts/activate
    ```
  - CMD:
    ```cmd
    python -m venv .venv
    .venv\Scripts\activate
    ```
  - PowerShell:
    ```powershell
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    # Si falla por política de ejecución:
    Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force
    .\.venv\Scripts\Activate.ps1
    ```

- Instalar dependencias y preparar DB

  ```bash
  pip install -r backend/requirements.txt
  python backend/manage.py migrate
  python backend/manage.py createsuperuser
  ```

- Iniciar Redis

  - Local:
    ```bash
    redis-server
    ```
  - Docker:
    ```bash
    docker run -d --name redis -p 6379:6379 redis:7-alpine
    docker exec -it redis redis-cli ping
    ```

- Levantar servidor Django
  ```bash
  python backend/manage.py runserver
  ```

Acceso del docente (Admin)

- URL del Admin: `http://127.0.0.1:8000/admin/`
- Credenciales de evaluación:
  - Usuario: `Ariel`
  - Contraseña: `12345678`
- Iniciar el servidor desde la carpeta `backend/`:
  - `../venv/Scripts/python.exe manage.py runserver`
- Requisitos previos para que el Admin funcione:
  - Redis activo en `127.0.0.1:6379`
  - Servidor Django corriendo en `http://127.0.0.1:8000/`
- Verificar Redis rápidamente (opcional):

  ```bash
  # Si tenés redis-cli
  redis-cli -h 127.0.0.1 -p 6379 ping
  # O con Python del entorno
  python -c "import redis; print(redis.Redis(host='127.0.0.1', port=6379).ping())"
  ```

- Abrir cliente y admin

  - Git Bash:
    ```bash
    explorer.exe "http://127.0.0.1:8000/frontend/login.html"
    explorer.exe "http://127.0.0.1:8000/admin/"
    ```
  - CMD:
    ```cmd
    start "" http://127.0.0.1:8000/frontend/login.html
    start "" http://127.0.0.1:8000/admin/
    ```
  - PowerShell:
    ```powershell
    Start-Process "http://127.0.0.1:8000/frontend/login.html"
    Start-Process "http://127.0.0.1:8000/admin/"
    ```

- Registrar usuario cliente (opcional vía API)
  ```bash
  curl -X POST -H "Content-Type: application/json" \
       -d '{"username":"cliente","password":"cliente123"}' \
       http://127.0.0.1:8000/api/register/
  ```

URLs de Cliente

- Login: `http://127.0.0.1:8000/frontend/login.html`
- Registro: `http://127.0.0.1:8000/frontend/register.html`
- Subasta: `http://127.0.0.1:8000/frontend/subasta.html`
- Admin: `http://127.0.0.1:8000/admin/`

Flujo de prueba (evaluación)

- Ingresar en `http://127.0.0.1:8000/frontend/login.html` con el superusuario.
- Redirección a `subasta.html` y conexión al WebSocket sin errores.
- Abrir ventana de incógnito, loguear otro usuario y entrar a la misma subasta.
- Pujar en la ventana normal y confirmar actualización instantánea del precio en incógnito.

Pasos del docente (ejecución organizada)

- Iniciar Redis/Memurai en `127.0.0.1:6379`.
- Aplicar migraciones y crear superusuario.
- Levantar servidor: `python backend/manage.py runserver`.
- Crear una Subasta activa desde el Admin.
- Abrir `http://127.0.0.1:8000/frontend/login.html` y loguearse.
- En incógnito, ingresar con otro usuario y abrir la misma subasta.
- Realizar una puja y verificar la actualización en tiempo real en ambas ventanas.

Simulación de cliente

- Abrir `frontend/login.html` y loguearse como cliente.
  - Si necesitás crear un cliente: abrir `frontend/register.html` y registrar un usuario (ej: usuario `cliente`, contraseña `cliente123`).
- Tras el login, se redirige a `subasta.html`.
  - Asegurá que exista una subasta activa (por ejemplo, creada desde el Admin con ID 1).
- Para simular dos usuarios:
  - Ventana normal: usuario A inicia sesión y realiza una puja.
  - Ventana de incógnito: usuario B inicia sesión en la misma subasta y observa la actualización en tiempo real.
