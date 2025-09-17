
import pandas as pd
import numpy as np

class SportDBTransform:
    def __init__(self, df):
        self.df = df

    def clean(self):
        df = self.df.copy()
        print("Iniciando transformación de datos (WorldCupMatches)...")

        # Renombrar columnas para usar nombres sin espacios (opcional, mantenemos originales donde sea posible)
        # Limpieza de espacios en columnas de texto
        text_cols = [
            'Stage', 'Stadium', 'City', 'Home Team Name', 'Away Team Name',
            'Win conditions', 'Referee', 'Assistant 1', 'Assistant 2',
            'Home Team Initials', 'Away Team Initials'
        ]
        for col in text_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

        # Parseo de fecha y hora
        if 'Datetime' in df.columns:
            df['Datetime'] = pd.to_datetime(df['Datetime'].str.strip(), errors='coerce', dayfirst=True, infer_datetime_format=True)
            df['Date'] = df['Datetime'].dt.date
            df['Time'] = df['Datetime'].dt.time

        # Asegurar tipos numéricos
        numeric_cols = {
            'Year': 'Int64',
            'Home Team Goals': 'Int64',
            'Away Team Goals': 'Int64',
            'Attendance': 'Int64',
            'Half-time Home Goals': 'Int64',
            'Half-time Away Goals': 'Int64',
            'RoundID': 'Int64',
            'MatchID': 'Int64'
        }
        for col, dtype in numeric_cols.items():
            if col in df.columns:
                # Attendance puede venir con comas o espacios
                if col == 'Attendance':
                    df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '', regex=False).str.strip(), errors='coerce')
                else:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                df[col] = df[col].astype('Int64')

        # Filtrar filas inválidas: requiere nombres de equipos y goles
        required_cols = ['Home Team Name', 'Away Team Name', 'Home Team Goals', 'Away Team Goals']
        existing_required = [c for c in required_cols if c in df.columns]
        initial_count = len(df)
        df = df.dropna(subset=existing_required)
        if 'Home Team Name' in df.columns:
            df = df[df['Home Team Name'].str.strip() != '']
        if 'Away Team Name' in df.columns:
            df = df[df['Away Team Name'].str.strip() != '']
        print(f"Filas eliminadas por datos faltantes: {initial_count - len(df)}")

        # Columnas derivadas
        if {'Home Team Goals', 'Away Team Goals'}.issubset(df.columns):
            df['TotalGoals'] = df['Home Team Goals'] + df['Away Team Goals']
            df['GoalDiff'] = df['Home Team Goals'] - df['Away Team Goals']

            # Resultado discreto: H, A, D
            df['Result'] = np.where(
                df['Home Team Goals'] > df['Away Team Goals'], 'H',
                np.where(df['Home Team Goals'] < df['Away Team Goals'], 'A', 'D')
            )

            # Ganador textual
            df['Winner'] = np.where(
                df['Home Team Goals'] > df['Away Team Goals'], df['Home Team Name'],
                np.where(df['Home Team Goals'] < df['Away Team Goals'], df['Away Team Name'], 'Draw')
            )

        # Normalizar Win conditions (vacíos a NaN)
        if 'Win conditions' in df.columns:
            df['Win conditions'] = df['Win conditions'].replace({'': np.nan, ' ': np.nan}).str.strip()
            df.loc[df['Win conditions'] == '', 'Win conditions'] = np.nan

        # Estandarizar Stage a título con capitalización
        if 'Stage' in df.columns:
            df['Stage'] = df['Stage'].str.strip().str.title()

        # Limpiar ciudades/sedes: remover dobles espacios
        for place_col in ['City', 'Stadium']:
            if place_col in df.columns:
                df[place_col] = df[place_col].str.replace(r"\s+", " ", regex=True)

        # Asegurar Year desde Datetime si falta
        if 'Year' in df.columns and 'Datetime' in df.columns:
            missing_year = df['Year'].isna()
            if missing_year.any():
                df.loc[missing_year, 'Year'] = df.loc[missing_year, 'Datetime'].dt.year.astype('Int64')

        # Reorden sugerido (si existen)
        preferred_order = [
            'Year', 'Datetime', 'Date', 'Time', 'Stage', 'Stadium', 'City',
            'Home Team Name', 'Home Team Goals', 'Away Team Goals', 'Away Team Name',
            'Result', 'Winner', 'Win conditions', 'Attendance',
            'Half-time Home Goals', 'Half-time Away Goals',
            'RoundID', 'MatchID', 'Home Team Initials', 'Away Team Initials',
            'TotalGoals', 'GoalDiff'
        ]
        ordered_cols = [c for c in preferred_order if c in df.columns]
        other_cols = [c for c in df.columns if c not in ordered_cols]
        df = df[ordered_cols + other_cols]

        self.df = df.reset_index(drop=True)
        print(f"Transformación completada. Registros finales: {len(df)}")
        return self.df
