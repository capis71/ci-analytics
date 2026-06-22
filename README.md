# Clínica Inteligente — Analytics de Newsletter

Panel de tracking de aperturas, clics, feedback, temas e interacciones de WhatsApp para la newsletter de Clínica Inteligente.

## Endpoints de tracking

| Endpoint | Descripción |
|----------|-------------|
| `GET /track/open` | Pixel de apertura (imagen 1×1) |
| `GET /track/click` | Redirección con tracking de clic |
| `GET /feedback` | Captura valoraciones y temas |
| `GET /track/whatsapp` | Tracking de compartir por WhatsApp |

## Panel web

Accede a `/` para ver el dashboard con:
- Métricas globales (enviados, aperturas, clics, valoraciones)
- Gráfica de tendencia por edición
- Tabla de ediciones con tasas de apertura y clic
- Detalle por edición: qué hizo cada suscriptor
- Exportación a CSV

## Variables de entorno

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `PORT` | Puerto del servidor | `8080` |
| `DB_PATH` | Ruta de la base de datos SQLite | `/data/analytics.db` |
| `SECRET_KEY` | Clave secreta (opcional) | `mi-clave-secreta` |

## Despliegue en Railway

1. Sube este directorio a un repositorio GitHub
2. En Railway: New Project → Deploy from GitHub repo
3. Añade un volumen en `/data` para persistencia de la base de datos
4. Railway asignará automáticamente una URL pública
5. Configura `ANALYTICS_URL` en el script de envío con esa URL

## Integración con el script de envío

En el script `enviar_newsletter_ghl.py`, configura:

```bash
export ANALYTICS_URL="https://tu-proyecto.up.railway.app"
```

El script inyectará automáticamente el pixel de apertura y los links de tracking en cada email.
