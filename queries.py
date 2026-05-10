import sqlite3
import pandas as pd

def conectar():
    return sqlite3.connect("data/ibex35.db")

def ejecutar(conn, query, titulo):
    print(f"\n{'='*50}")
    print(f" {titulo}")
    print('='*50)
    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))
    return df

if __name__ == "__main__":
    conn = conectar()

    ejecutar(conn, """
        SELECT nombre, sector, market_cap_m, margen_neto
        FROM empresas
        ORDER BY market_cap_m DESC
        LIMIT 10
    """, "Top 10 empresas por Market Cap")

    ejecutar(conn, """
        SELECT sector,
               COUNT(*) as num_empresas,
               ROUND(AVG(margen_neto), 2) as margen_neto_medio,
               ROUND(AVG(per), 2) as per_medio,
               ROUND(SUM(market_cap_m), 2) as market_cap_total
        FROM empresas
        WHERE sector != 'Otros'
        GROUP BY sector
        ORDER BY market_cap_total DESC
    """, "Análisis por sector")

    ejecutar(conn, """
        SELECT nombre, sector, margen_neto, per, roe
        FROM empresas
        WHERE per > 0 AND per < 30
        AND roe > 10
        AND margen_neto > 10
        ORDER BY roe DESC
    """, "Empresas con buenos fundamentales (PER<30, ROE>10%, Margen>10%)")

    ejecutar(conn, """
        SELECT nombre, sector, deuda_ebitda, margen_neto
        FROM empresas
        WHERE deuda_ebitda > 3
        ORDER BY deuda_ebitda DESC
    """, "Empresas más endeudadas (Deuda/EBITDA > 3)")

    ejecutar(conn, """
        SELECT nombre, sector,
               ROUND(cash_m / market_cap_m * 100, 2) as cash_sobre_cap
        FROM empresas
        WHERE market_cap_m > 0 AND cash_m > 0
        ORDER BY cash_sobre_cap DESC
        LIMIT 10
    """, "Empresas con más caja relativa a su capitalización")

    conn.close()