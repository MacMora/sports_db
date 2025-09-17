# Sports Database ETL - World Cup Matches

Este proyecto implementa un pipeline ETL (Extract, Transform, Load) para procesar datos de partidos de la Copa del Mundo de Fútbol, incluyendo limpieza de datos y generación de visualizaciones.

## 📋 Descripción

El sistema procesa el archivo `WorldCupMatches.csv` que contiene información histórica de partidos de la Copa del Mundo, desde 1930 hasta la actualidad. El pipeline incluye:

- **Extracción**: Lectura del archivo CSV de partidos
- **Transformación**: Limpieza y enriquecimiento de datos
- **Carga**: Guardado del dataset limpio y generación de visualizaciones

## 🗂️ Estructura del Proyecto

```
sports_db/
├── config/
│   ├── __init__.py
│   └── configuraciones.py      # Configuración de rutas y BD
├── extract/
│   ├── __init__.py
│   ├── files/
│   │   └── WorldCupMatches.csv # Dataset original
│   └── sport_dbExtract.py      # Módulo de extracción
├── transform/
│   ├── __init__.py
│   └── sport_dbTransform.py    # Módulo de transformación
├── load/
│   ├── __init__.py
│   └── sport_dbLoad.py         # Módulo de carga a BD
├── main.py                     # Script principal
├── requirements.txt            # Dependencias
└── README.md                   # Este archivo
```

## 🚀 Instalación

1. **Clonar el repositorio**:
   ```bash
   git clone <repository-url>
   cd sports_db
   ```

2. **Crear entorno virtual**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**:
   Crear archivo `.env` en la raíz del proyecto:
   ```env
   INPUT_PATH=extract/files/WorldCupMatches.csv
   OUTPUT_PATH=output/worldcup_matches_clean.csv
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=sports_db
   DB_USER=tu_usuario
   DB_PASSWORD=tu_password
   ```

## 📊 Datos de Entrada

El archivo `WorldCupMatches.csv` contiene las siguientes columnas principales:

- **Year**: Año del mundial
- **Datetime**: Fecha y hora del partido
- **Stage**: Fase del torneo (Group, Quarter-finals, Semi-finals, Final, etc.)
- **Stadium**: Estadio donde se jugó
- **City**: Ciudad sede
- **Home Team Name**: Equipo local
- **Home Team Goals**: Goles del equipo local
- **Away Team Goals**: Goles del equipo visitante
- **Away Team Name**: Equipo visitante
- **Attendance**: Asistencia al partido
- **Referee**: Árbitro principal
- Y más...

## 🔧 Uso

### Ejecución Completa del Pipeline

```bash
python main.py
```

### Módulos Individuales

#### Extracción
```python
from extract.sport_dbExtract import SportDBExtractor
from config.configuraciones import configuracion

config = configuracion()
extractor = SportDBExtractor(config.INPUT_PATH)
df = extractor.extract()
```

#### Transformación
```python
from transform.sport_dbTransform import SportDBTransform

transformer = SportDBTransform(df)
df_clean = transformer.clean()
```

## 🧹 Transformaciones Aplicadas

### Limpieza de Datos
- **Parseo de fechas**: Conversión de `Datetime` a formato estándar
- **Tipos numéricos**: Conversión de goles, asistencia, años a enteros
- **Limpieza de texto**: Eliminación de espacios extra en nombres de equipos, estadios, etc.
- **Valores faltantes**: Manejo de datos nulos en columnas críticas

### Columnas Derivadas
- **TotalGoals**: Suma de goles de ambos equipos
- **GoalDiff**: Diferencia de goles (local - visitante)
- **Result**: Resultado del partido (H=Local, A=Visitante, D=Empate)
- **Winner**: Nombre del equipo ganador o "Draw" para empates
- **Date/Time**: Separación de fecha y hora del campo `Datetime`

### Normalización
- **Stage**: Estandarización a formato título
- **Win conditions**: Limpieza de condiciones de victoria
- **Ciudades/Estadios**: Normalización de espacios múltiples

## 📈 Visualizaciones Generadas

El sistema genera automáticamente 3 gráficas con Seaborn:

1. **`plot_total_goles_por_anio.png`**: Evolución de goles totales por año
2. **`plot_asistencia_media_por_estadio_top10.png`**: Top 10 estadios por asistencia media
3. **`plot_top10_paises_con_mas_victorias.png`**: Países con más victorias en mundiales

## 📁 Archivos de Salida

- **CSV limpio**: Guardado en la ruta especificada en `OUTPUT_PATH`
- **Gráficas**: Guardadas en la misma carpeta que el CSV limpio
- **Logs**: Información de progreso en consola

## 🛠️ Dependencias

- **pandas**: Manipulación de datos
- **numpy**: Operaciones numéricas
- **seaborn**: Visualizaciones
- **matplotlib**: Gráficos base
- **python-dotenv**: Variables de entorno
- **sqlalchemy**: Conexión a base de datos (opcional)
- **psycopg2**: Driver PostgreSQL (opcional)

## ⚙️ Configuración Avanzada

### Personalización de Transformaciones

Para modificar las transformaciones, edita `transform/sport_dbTransform.py`:

```python
def clean(self):
    df = self.df.copy()
    # Agregar tus transformaciones personalizadas aquí
    return df
```

### Personalización de Visualizaciones

Para modificar las gráficas, edita la sección correspondiente en `main.py`:

```python
# Gráfica personalizada
plt.figure(figsize=(12, 8))
sns.barplot(data=mi_data, x='columna_x', y='columna_y')
plt.title('Mi Gráfica Personalizada')
```

## 🐛 Solución de Problemas

### Error de Codificación
Si hay problemas con caracteres especiales:
```python
# En sport_dbExtract.py
df = pd.read_csv(self.csv_path, encoding='latin1')
```

### Error de Memoria
Para datasets muy grandes:
```python
# Procesar en chunks
chunk_size = 1000
for chunk in pd.read_csv(file_path, chunksize=chunk_size):
    # Procesar chunk
```

### Dependencias Faltantes
```bash
pip install --upgrade -r requirements.txt
```

## 📝 Notas de Desarrollo

- El proyecto está diseñado para ser modular y extensible
- Cada fase del ETL puede ejecutarse independientemente
- Las transformaciones están optimizadas para datos de fútbol/mundiales
- El sistema maneja automáticamente diferentes formatos de fecha

## 🤝 Contribuciones

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Contacto

Para preguntas o sugerencias, contacta al equipo de desarrollo.

---

**Versión**: 1.0.0  
**Última actualización**: 2024
