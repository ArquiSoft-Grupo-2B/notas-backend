# Sistema de Notas - Backend

Backend de un sistema de creación de notas desarrollado con Flask, PostgreSQL y autenticación JWT.

## Tecnologías

- **Flask** - Framework web
- **SQLAlchemy** - ORM para base de datos
- **PostgreSQL** - Base de datos
- **Flask-JWT-Extended** - Autenticación JWT
- **Docker** - Containerización

## Estructura del Proyecto

```
notas-backend/
├── app/
│   ├── __init__.py          # Factory de la aplicación
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # Modelo Usuario
│   │   └── note.py          # Modelo Nota
│   └── routes/
│       ├── __init__.py
│       ├── auth.py          # Rutas de autenticación
│       └── notes.py         # Rutas de notas
├── config.py                # Configuración
├── run.py                   # Punto de entrada
├── requirements.txt         # Dependencias
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Construir y ejecutar los contenedores
docker-compose up --build

# Para ejecutar en segundo plano
docker-compose up -d --build
```

La aplicación estará disponible en `http://localhost:5000`

### Documentación Swagger

Una vez que la aplicación esté corriendo, puedes acceder a la documentación interactiva de la API en:

- **Swagger UI**: `http://localhost:5000/docs`
- **API Spec JSON**: `http://localhost:5000/apispec.json`

Desde Swagger UI puedes:
- Ver todos los endpoints disponibles
- Probar los endpoints directamente desde el navegador
- Ver los esquemas de request/response
- Autenticarte con JWT para probar rutas protegidas

### Sin Docker (Desarrollo local)

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual (Windows)
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
# Asegúrate de tener PostgreSQL corriendo y configurar DATABASE_URL

# Ejecutar la aplicación
python run.py
```

## API Endpoints

### Autenticación

#### Registrar Usuario
```http
POST /api/auth/register
Content-Type: application/json

{
    "username": "usuario1",
    "password": "contraseña123"
}
```

**Respuesta exitosa (201):**
```json
{
    "message": "Usuario creado exitosamente",
    "user": {
        "id": 1,
        "username": "usuario1"
    }
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
    "username": "usuario1",
    "password": "contraseña123"
}
```

**Respuesta exitosa (200):**
```json
{
    "message": "Login exitoso",
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "username": "usuario1"
    }
}
```

### Notas (Rutas Protegidas)

> **Nota:** Todas las rutas de notas requieren el header `Authorization: Bearer <token>`

#### Crear Nota
```http
POST /api/notes
Authorization: Bearer <token>
Content-Type: application/json

{
    "content": "Esta es mi primera nota"
}
```

**Respuesta exitosa (201):**
```json
{
    "message": "Nota creada exitosamente",
    "note": {
        "id": 1,
        "user_id": 1,
        "content": "Esta es mi primera nota",
        "created_at": "2025-12-11T10:30:00"
    }
}
```

#### Obtener Notas del Usuario
```http
GET /api/notes
Authorization: Bearer <token>
```

**Respuesta exitosa (200):**
```json
{
    "notes": [
        {
            "id": 2,
            "user_id": 1,
            "content": "Segunda nota",
            "created_at": "2025-12-11T11:00:00"
        },
        {
            "id": 1,
            "user_id": 1,
            "content": "Primera nota",
            "created_at": "2025-12-11T10:30:00"
        }
    ]
}
```

## Modelos de Datos

### Usuario
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer (PK) | Identificador único |
| username | String(80) | Nombre de usuario único |
| password_hash | String(256) | Contraseña hasheada |

### Nota
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer (PK) | Identificador único |
| user_id | Integer (FK) | ID del usuario propietario |
| content | Text | Contenido de la nota |
| created_at | DateTime | Fecha de creación |

## Códigos de Error

- `400` - Bad Request (datos faltantes o inválidos)
- `401` - Unauthorized (credenciales inválidas o token faltante)
- `409` - Conflict (usuario ya existe)
