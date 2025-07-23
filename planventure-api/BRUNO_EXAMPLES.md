# Ejemplos de peticiones para Bruno API Client

## 1. Health Check
GET http://127.0.0.1:5000/health

## 2. Registro de Usuario
POST http://127.0.0.1:5000/auth/register
Content-Type: application/json

{
    "email": "usuario@ejemplo.com",
    "password": "mipassword123"
}

## 3. Login de Usuario
POST http://127.0.0.1:5000/auth/login
Content-Type: application/json

{
    "email": "usuario@ejemplo.com",
    "password": "mipassword123"
}

## 4. Obtener Perfil (requiere token JWT)
GET http://127.0.0.1:5000/auth/profile
Authorization: Bearer YOUR_ACCESS_TOKEN_HERE

---

## Formato de respuesta esperado para registro exitoso:
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "email": "usuario@ejemplo.com"
    },
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

## Posibles errores comunes:

### Email inválido (400):
{
    "error": "invalid_email",
    "message": "Please provide a valid email address"
}

### Usuario ya existe (409):
{
    "error": "user_exists",
    "message": "User with this email already exists"
}

### Contraseña muy corta (400):
{
    "error": "weak_password",
    "message": "Password must be at least 6 characters long"
}
