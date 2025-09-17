from config.configuraciones import configuracion
from extract.sport_dbExtract import SportDBExtractor
from transform.sport_dbTransform import SportDBTransform
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os

def main():
    print("=== INICIANDO PROCESO ETL PARA WORLD CUP MATCHES ===")
    
    # Configuración
    config = configuracion()
    print(f"Archivo de entrada: {config.INPUT_PATH}")
    print(f"OUTPUT_PATH: {config.OUTPUT_PATH}")
    
    # 1. EXTRACCIÓN
    print("\n--- FASE 1: EXTRACCIÓN ---")
    extractor = SportDBExtractor(config.INPUT_PATH)
    df = extractor.extract()
    if df is None:
        print("❌ No se pudo extraer datos. Terminando proceso ETL.")
        return
    
    print(f"✅ Extracción exitosa: {len(df)} registros extraídos")

    # 2. TRANSFORMACIÓN
    print("\n--- FASE 2: TRANSFORMACIÓN ---")
    transformer = SportDBTransform(df)
    df_transformed = transformer.clean()
    
    if df_transformed is None or len(df_transformed) == 0:
        print("❌ Error en la transformación. Terminando proceso ETL.")
        return
    
    print(f"✅ Transformación exitosa: {len(df_transformed)} registros transformados")

    # 3. GUARDAR CSV LIMPIO EN OUTPUT_PATH
    print("\n--- FASE 3: GUARDADO CSV LIMPIO ---")
    try:
        # Crear carpeta destino si no existe
        output_dir = os.path.dirname(config.OUTPUT_PATH) or "."
        os.makedirs(output_dir, exist_ok=True)
        df_transformed.to_csv(config.OUTPUT_PATH, index=False)
        print(f"✅ CSV limpio guardado en: {config.OUTPUT_PATH}")
    except Exception as e:
        print(f"❌ Error al guardar el CSV limpio: {e}")
        return

    # 4. LECTURA DESDE OUTPUT_PATH PARA GRAFICAR
    print("\n--- FASE 4: LECTURA PARA GRÁFICAS ---")
    try:
        df_plot = pd.read_csv(config.OUTPUT_PATH)
        # Reconvertir fecha si existe
        if 'Datetime' in df_plot.columns:
            df_plot['Datetime'] = pd.to_datetime(df_plot['Datetime'], errors='coerce')
        if 'Year' in df_plot.columns:
            df_plot['Year'] = pd.to_numeric(df_plot['Year'], errors='coerce')
        if 'Attendance' in df_plot.columns:
            df_plot['Attendance'] = pd.to_numeric(df_plot['Attendance'], errors='coerce')
        if 'TotalGoals' in df_plot.columns:
            df_plot['TotalGoals'] = pd.to_numeric(df_plot['TotalGoals'], errors='coerce')
    except Exception as e:
        print(f"❌ Error al leer OUTPUT_PATH para graficar: {e}")
        return

    # 5. GENERACIÓN DE 3 GRÁFICAS CON SEABORN
    print("\n--- FASE 5: GRÁFICAS ---")
    sns.set(style="whitegrid")
    plots = []

    # Gráfica 1: Total de goles por año
    if {'Year', 'TotalGoals'}.issubset(df_plot.columns):
        goals_per_year = (
            df_plot.dropna(subset=['Year'])
                   .groupby('Year', as_index=False)['TotalGoals']
                   .sum()
                   .sort_values('Year')
        )
        plt.figure(figsize=(10, 5))
        sns.lineplot(data=goals_per_year, x='Year', y='TotalGoals', marker='o')
        plt.title('Total de goles por año (Copa del Mundo)')
        plt.xlabel('Año')
        plt.ylabel('Goles totales')
        plot1_path = os.path.join(output_dir, 'plot_total_goles_por_anio.png')
        plt.tight_layout()
        plt.savefig(plot1_path)
        plt.close()
        plots.append(plot1_path)

    # Gráfica 2: Asistencia media por estadio (Top 10)
    if {'Stadium', 'Attendance'}.issubset(df_plot.columns):
        stad_att = (
            df_plot.dropna(subset=['Stadium'])
                   .groupby('Stadium', as_index=False)['Attendance']
                   .mean()
                   .sort_values('Attendance', ascending=False)
                   .head(10)
        )
        plt.figure(figsize=(12, 6))
        sns.barplot(data=stad_att, x='Attendance', y='Stadium', palette='viridis')
        plt.title('Asistencia media por estadio (Top 10)')
        plt.xlabel('Asistencia media')
        plt.ylabel('Estadio')
        plot2_path = os.path.join(output_dir, 'plot_asistencia_media_por_estadio_top10.png')
        plt.tight_layout()
        plt.savefig(plot2_path)
        plt.close()
        plots.append(plot2_path)

    # Gráfica 3: Países con más victorias (excluye empates) Top 10
    if 'Winner' in df_plot.columns:
        winners = (
            df_plot[df_plot['Winner'].notna() & (df_plot['Winner'] != 'Draw')]
                .groupby('Winner', as_index=False)
                .size()
                .sort_values('size', ascending=False)
                .head(10)
        )
        plt.figure(figsize=(12, 6))
        sns.barplot(data=winners, x='size', y='Winner', palette='crest')
        plt.title('Top 10 países con más victorias en partidos de Mundial')
        plt.xlabel('Número de victorias')
        plt.ylabel('País')
        plot3_path = os.path.join(output_dir, 'plot_top10_paises_con_mas_victorias.png')
        plt.tight_layout()
        plt.savefig(plot3_path)
        plt.close()
        plots.append(plot3_path)

    if plots:
        print("✅ Gráficas generadas:")
        for p in plots:
            print(f" - {p}")
    else:
        print("⚠️ No se generaron gráficas; faltan columnas necesarias en el dataset limpio.")

    print("\n=== PROCESO ETL COMPLETADO EXITOSAMENTE ===")
    print("Datos limpios y gráficas guardadas en la ruta de salida.")

if __name__ == "__main__":
    main()