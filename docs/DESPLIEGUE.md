# Desplegar Capacita (híbrido gratuito)

Preparado el 30/11/2026. **Todavía no se ha desplegado**: esta guía deja todo listo para que
Fahida lo haga con su cuenta. Costo: $0, sin tarjeta.

## Cómo queda

| Parte | Dónde | Por qué |
| --- | --- | --- |
| Frontend (`dist/`) | Render, sitio estático `capacita-web` | Gratis, HTTPS, no se duerme |
| API FastAPI (`backend/`) | Render, servicio web `capacita-api` (free) | No usa el sandbox; solo Supabase y Gemini |
| Trabajador + bot de Telegram | PC de Fahida (WSL + Docker + gVisor) | Necesita Linux x86_64 con `runsc` y las imágenes de la caja de herramientas |
| Base de datos, Auth, archivos | Supabase (el mismo proyecto de siempre) | Sin cambios |

El trabajador no recibe peticiones de internet: lee la cola en Supabase. Por eso puede quedarse en
el PC aunque la web y la API estén publicadas.

**Límites honestos**

- Las herramientas solo se ejecutan mientras el PC esté encendido y con el trabajador abierto.
  Si está apagado, los pedidos esperan en la cola de Supabase y el trabajador los toma al volver
  (no verificado con el PC apagado mucho rato; la pantalla puede dejar de esperar antes).
- La API free de Render se duerme tras 15 min sin uso; la primera petición tarda unos 50 s.
  Antes de una presentación, abre `https://<api>.onrender.com/api/health` un minuto antes.
- El chat, la biblioteca, el planner y la comunidad funcionan sin el PC; crear o ejecutar
  herramientas, no.

## Pasos (una sola vez)

### 1. Subir la rama a GitHub

Render despliega desde GitHub. `render.yaml` debe estar en la rama que se elija.

### 2. Crear el Blueprint en Render

1. Entra en [dashboard.render.com](https://dashboard.render.com) con GitHub (plan gratuito).
2. **New → Blueprint**, elige el repositorio y la rama. Render lee `render.yaml` y propone
   `capacita-api` y `capacita-web`.
3. Te pedirá los valores marcados `sync: false`. Cópialos de `backend/.env` y `.env` locales
   (nunca los pegues en Git ni en el chat):

| Variable | Servicio | Valor |
| --- | --- | --- |
| `SUPABASE_URL`, `SUPABASE_ANON_KEY` | api | Los de `backend/.env` |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | api | Los de `backend/.env` |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` | api | Los de `backend/.env` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_TOKEN_KEY` | api | Los de `backend/.env`; **la misma `GOOGLE_TOKEN_KEY`** que usa el trabajador |
| `CONECTORES_CONTACTO` | api | El de `backend/.env` (o vacío) |
| `ALLOWED_ORIGINS`, `FRONTEND_URL` | api | `https://capacita-web.onrender.com` |
| `GOOGLE_REDIRECT_URI` | api | `https://capacita-api.onrender.com/api/google/callback` |
| `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | web | Los de `.env` |
| `VITE_API_URL` | web | `https://capacita-api.onrender.com/api` |

Si Render da otro nombre (por ejemplo `capacita-api-x1y2.onrender.com` porque el nombre ya
existía), corrige esas URL en **Environment** de cada servicio y vuelve a desplegar. Las `VITE_*`
se leen al compilar: tras cambiarlas, **Manual Deploy → Deploy latest commit** en `capacita-web`.

`ALLOWED_ORIGINS` acepta una o varias URL separadas por comas (o lista JSON). Para probar también
en local: `https://capacita-web.onrender.com,http://localhost:5173`.

### 3. Supabase: permitir la nueva dirección

Supabase → **Authentication → URL Configuration**:

- **Site URL**: `https://capacita-web.onrender.com`
- **Redirect URLs**: añade `https://capacita-web.onrender.com` y conserva `http://localhost:5173`.

Sin esto, el correo de confirmación y el inicio de sesión con Google vuelven a localhost.

### 4. Google Cloud (solo si se usa «Conectar Google»)

En el cliente OAuth web, **Authorized redirect URIs**: añade
`https://capacita-api.onrender.com/api/google/callback`. El de localhost puede quedarse.

### 5. Encender el trabajador en el PC

```powershell
powershell -ExecutionPolicy Bypass -File scripts\demo\iniciar-demo.ps1 -SoloTrabajador
```

Comprueba el sandbox, arranca el trabajador (que también atiende el bot de Telegram) y no abre
backend ni frontend locales. Usa `backend/.env` como siempre. **Solo puede haber un trabajador**:
no lo arranques en otro equipo a la vez (el bot de Telegram dejaría de recibir mensajes).

## Comprobar que quedó bien

1. `https://capacita-api.onrender.com/api/health` responde `healthy`.
2. Abre `https://capacita-web.onrender.com`, inicia sesión y entra a la biblioteca.
3. Con el trabajador encendido, ejecuta una herramienta ya probada y mira el resultado.
4. Desde otra cuenta, un recurso privado ajeno debe dar 404 (igual que en local).
5. Si el navegador muestra error de CORS: `ALLOWED_ORIGINS` no coincide exactamente con la URL
   de la web (esquema `https://`, sin barra final se normaliza solo).

## Qué se validó al preparar esto (30/11/2026)

- `backend/requirements.txt` instalado en un entorno Python 3.12.9 limpio: la API importa,
  `/api/health` 200, 51 rutas en OpenAPI, CORS correcto.
- `ALLOWED_ORIGINS` con comas fallaba al arrancar (solo aceptaba JSON); corregido con pruebas
  (`tests/test_config_despliegue.py`).
- **No probado**: el despliegue real en Render, Supabase con la URL nueva ni Google con el
  callback nuevo; dependen de la cuenta de Fahida.

## Más adelante: todo en un servidor

Para que funcione con el PC apagado hace falta una VM Linux **x86_64** (2–4 GB) con Docker y
gVisor: `scripts/maintenance/setup_sandbox_wsl.sh` sirve de base (sin la parte de WSL). Las
imágenes de la caja de herramientas están fijadas por ID (`execution_engine.py`,
`sandbox_runner.py`): hay que **copiarlas** con `docker save` / `docker load`, que conservan el ID.
Reconstruirlas daría otro ID y las herramientas ya probadas dejarían de pasar la verificación.
Requiere cuenta y posible costo: decidirlo antes con autorización.
