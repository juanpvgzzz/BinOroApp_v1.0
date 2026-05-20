# BinOro API - Backend

Backend REST API real para BinOroApp. Persistencia en PostgreSQL, JWT, bcrypt y control de roles.

## Stack

- **FastAPI** - Framework web
- **PostgreSQL** - Base de datos
- **SQLAlchemy** - ORM
- **Alembic** - Migraciones
- **JWT** - Autenticación
- **Bcrypt** - Hashing de contraseñas

## Requisitos

- Python 3.12+
- PostgreSQL (local, Supabase, o Neon)

## Instalación

```bash
cd backend

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
# .venv\Scripts\activate    # Windows

# Instalar dependencias
pip install -r requirements.txt
```

## Configuración

1. Copia el archivo de ejemplo:

```bash
cp .env.example .env
```

2. Edita `.env`:

```env
DATABASE_URL=postgresql://user:password@host:5432/binoro
SECRET_KEY=una-clave-secreta-aleatoria-de-32-caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_URL=http://localhost:4200
APP_ENV=development
INITIAL_ADMIN_EMAIL=admin@binoro.com
INITIAL_ADMIN_PASSWORD=123456
INITIAL_ADMIN_NAME=Administrador
```

| Variable | Descripción |
|---|---|
| `DATABASE_URL` | URI de conexión PostgreSQL |
| `SECRET_KEY` | Clave secreta para firmar JWT (cambiar en producción) |
| `APP_ENV` | `development` o `production` |
| `INITIAL_ADMIN_*` | Credenciales del admin que se crea automáticamente si no existe ninguno |

### Opciones gratuitas de PostgreSQL

**Supabase** (recomendado):
1. Crea cuenta en [supabase.com](https://supabase.com)
2. Crea un proyecto nuevo
3. Settings > Database > Connection string > Session mode
4. Copia el URI y pégalo en `DATABASE_URL`

**Neon**:
1. Crea cuenta en [neon.tech](https://neon.tech)
2. Crea un proyecto y copia el connection string

## Migraciones

Generar migración inicial (la primera vez):

```bash
alembic revision --autogenerate -m "initial"
```

Aplicar migraciones:

```bash
alembic upgrade head
```

## Seed mínimo

El seed solo crea datos esenciales para arrancar. **No crea productos, pedidos ni deudas falsos.**

```bash
python -m app.database.seed
```

Qué hace:
- Si no existe ningún ADMIN, crea uno con las credenciales de `.env`
- Si `APP_ENV=development`, crea usuarios de prueba
- Si no hay categorías, crea 6 categorías iniciales

Los datos reales (productos, pedidos, deudas) se crean desde la API o el frontend.

## Ejecutar el servidor

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Documentación interactiva

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Probar la API

### Login

`POST /auth/login` con:

```json
{
  "email": "admin@binoro.com",
  "password": "123456"
}
```

La respuesta incluye `access_token`. Haz clic en **Authorize** (candado en Swagger) y pega:

```
Bearer eyJhbGciOiJI...
```

### Usuarios de desarrollo

Cuando `APP_ENV=development`, el seed también crea:

| Email | Contraseña | Rol |
|---|---|---|
| andres@binoro.com | 123456 | ADMIN |
| maria@binoro.com | 123456 | EMPLOYEE |
| carlos@email.com | 123456 | CUSTOMER |

### Endpoints disponibles

| Módulo | Rutas | Roles |
|---|---|---|
| Auth | `POST /auth/login`, `POST /auth/register`, `POST /auth/forgot-password`, `POST /auth/reset-password`, `GET /auth/me` | Público / Autenticado |
| Users | `GET/POST/PUT/DELETE` | ADMIN. `GET /users/customers`: ADMIN+EMPLOYEE |
| Categories | `GET/POST/PUT/DELETE` | GET: autenticado. POST/PUT/DELETE: ADMIN |
| Products | `GET/POST/PUT/DELETE` + filtro `?category_id=` | GET: autenticado. POST/PUT/DELETE: ADMIN |
| Orders | `GET/POST`, `PATCH /{id}/status`, `DELETE` | Cliente ve solo sus pedidos. Empleado/Admin gestionan |
| Debts | `GET/POST`, `PATCH /{id}/pay`, `DELETE` | Cliente ve solo sus deudas. Empleado/Admin gestionan |

### Reglas de negocio

- El backend calcula subtotales y total (no confía en el frontend)
- Descuenta stock al crear pedido, lo restaura al cancelar **y al eliminar**
- Valida producto/categoría/usuario existente, stock suficiente, precio > 0, cantidad > 0
- No permite emails, categorías o productos duplicados
- Cliente solo ve sus propios pedidos y deudas
- Solo se pueden crear deudas a usuarios con rol CUSTOMER
- Soft delete en usuarios (is_active=false), productos y categorías con productos asociados
- Validación de categoría activa al asignar productos
- **Registro público**: crea cuenta CUSTOMER sin necesidad de admin
- **Recuperación de contraseña**: token seguro con expiración de 30 min, enlace visible en consola modo dev
- **user_id opcional**: CUSTOMER no necesita enviar user_id al crear pedido (se usa el del token)
- **Compatibilidad camelCase**: acepta `userId` y `productId` como alias de `user_id` y `product_id`

## Conectar con Angular

Para que el frontend consuma esta API:

1. Crear `environment.ts` con la URL de la API (`http://localhost:8000`)
2. Reemplazar los servicios mock por servicios HTTP usando `HttpClient`
3. Agregar un interceptor HTTP para:
   - Adjuntar el token JWT en `Authorization: Bearer ...`
   - Transformar snake_case (backend) a camelCase (Angular)
4. Adaptar los tipos de ID (el backend usa `int`, el frontend usa `string`)

## Despliegue en Render

1. Conecta tu repo de GitHub
2. Crea un nuevo Web Service
3. Configura:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `alembic upgrade head && python -m app.database.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Agrega las variables de entorno en el dashboard
