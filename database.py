import yfinance as yf
import pandas as pd
import sqlite3
from datetime import datetime

IBEX35 = {
    "Acciona": "ANA.MC", "Acciona Energía": "ANE.MC",
    "Acerinox": "ACX.MC", "ACS": "ACS.MC", "AENA": "AENA.MC",
    "Amadeus": "AMS.MC", "ArcelorMittal": "MTS.MC",
    "Banco Sabadell": "SAB.MC", "Bankinter": "BKT.MC",
    "BBVA": "BBVA.MC", "CaixaBank": "CABK.MC", "Cellnex": "CLNX.MC",
    "Enagás": "ENG.MC", "Endesa": "ELE.MC", "Ferrovial": "FER.MC",
    "Fluidra": "FDR.MC", "Grifols": "GRF.MC", "IAG": "IAG.MC",
    "Iberdrola": "IBE.MC", "Inditex": "ITX.MC", "Indra": "IDR.MC",
    "Colonial": "COL.MC", "Logista": "LOG.MC", "Mapfre": "MAP.MC",
    "Meliá": "MEL.MC", "Merlin": "MRL.MC", "Naturgy": "NTGY.MC",
    "Redeia": "RED.MC", "Repsol": "REP.MC", "Rovi": "ROVI.MC",
    "Sacyr": "SCYR.MC", "Santander": "SAN.MC", "Solaria": "SLR.MC",
    "Telefónica": "TEF.MC", "Unicaja": "UNI.MC"
}

SECTORES = {
    "Acciona": "Utilities", "Acciona Energía": "Utilities",
    "Acerinox": "Materiales", "ACS": "Construcción", "AENA": "Transporte",
    "Amadeus": "Tecnología", "ArcelorMittal": "Materiales",
    "Banco Sabadell": "Banca", "Bankinter": "Banca",
    "BBVA": "Banca", "CaixaBank": "Banca", "Cellnex": "Telecomunicaciones",
    "Enagás": "Utilities", "Endesa": "Utilities", "Ferrovial": "Construcción",
    "Fluidra": "Industrial", "Grifols": "Salud", "IAG": "Transporte",
    "Iberdrola": "Utilities", "Inditex": "Consumo", "Indra": "Tecnología",
    "Colonial": "Inmobiliario", "Logista": "Logística", "Mapfre": "Seguros",
    "Meliá": "Turismo", "Merlin": "Inmobiliario", "Naturgy": "Utilities",
    "Redeia": "Utilities", "Repsol": "Energía", "Rovi": "Salud",
    "Sacyr": "Construcción", "Santander": "Banca", "Solaria": "Utilities",
    "Telefónica": "Telecomunicaciones", "Unicaja": "Banca"
}

def crear_base_datos():
    conn = sqlite3.connect("data/ibex35.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS empresas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            ticker TEXT,
            sector TEXT,
            precio REAL,
            market_cap_m REAL,
            ingresos_m REAL,
            margen_bruto REAL,
            margen_neto REAL,
            ebitda_m REAL,
            per REAL,
            roe REAL,
            deuda_ebitda REAL,
            cash_m REAL,
            fecha_actualizacion TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_precios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT,
            fecha TEXT,
            precio_cierre REAL,
            volumen REAL
        )
    """)

    conn.commit()
    return conn

def cargar_datos(conn):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM empresas")
    
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    insertados = 0

    for nombre, ticker in IBEX35.items():
        try:
            info = yf.Ticker(ticker).info
            ingresos = info.get("totalRevenue", 0) or 0
            beneficio_bruto = info.get("grossProfits", 0) or 0
            beneficio_neto = info.get("netIncomeToCommon", 0) or 0
            ebitda = info.get("ebitda", 0) or 0
            market_cap = info.get("marketCap", 0) or 0
            deuda = info.get("totalDebt", 0) or 0
            cash = info.get("totalCash", 0) or 0
            per = info.get("trailingPE", 0) or 0
            roe = info.get("returnOnEquity", 0) or 0
            precio = info.get("currentPrice", 0) or 0

            margen_bruto = round(beneficio_bruto / ingresos * 100, 2) if ingresos else 0
            margen_neto = round(beneficio_neto / ingresos * 100, 2) if ingresos else 0
            deuda_ebitda = round(deuda / ebitda, 2) if ebitda else 0

            cursor.execute("""
                INSERT INTO empresas (nombre, ticker, sector, precio, market_cap_m,
                ingresos_m, margen_bruto, margen_neto, ebitda_m, per, roe, deuda_ebitda, cash_m, fecha_actualizacion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                nombre, ticker, SECTORES.get(nombre, "Otros"),
                precio, round(market_cap/1e6, 2), round(ingresos/1e6, 2),
                margen_bruto, margen_neto, round(ebitda/1e6, 2),
                round(per, 2), round(roe*100, 2), deuda_ebitda,
                round(cash/1e6, 2), fecha
            ))
            insertados += 1
            print(f"  {nombre} OK")
        except Exception as e:
            print(f"  Error {nombre}: {e}")

    conn.commit()
    print(f"\n{insertados} empresas insertadas en la base de datos")

def cargar_historico(conn):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM historico_precios")
    
    print("\nDescargando histórico de precios...")
    for nombre, ticker in IBEX35.items():
        try:
            datos = yf.Ticker(ticker).history(period="1y")
            if not datos.empty:
                for fecha, row in datos.iterrows():
                    cursor.execute("""
                        INSERT INTO historico_precios (ticker, fecha, precio_cierre, volumen)
                        VALUES (?, ?, ?, ?)
                    """, (ticker, str(fecha.date()), round(row["Close"], 2), row["Volume"]))
                print(f"  {nombre} OK")
        except Exception as e:
            print(f"  Error {nombre}: {e}")

    conn.commit()

if __name__ == "__main__":
    print("Creando base de datos...")
    conn = crear_base_datos()
    
    print("\nCargando datos financieros...")
    cargar_datos(conn)
    
    print("\nCargando histórico de precios...")
    cargar_historico(conn)
    
    conn.close()
    print("\nBase de datos creada en data/ibex35.db")