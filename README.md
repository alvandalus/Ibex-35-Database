# IBEX 35 — Base de Datos Financiera

Base de datos SQLite con datos financieros reales de las 35 empresas del IBEX 35, con consultas SQL de análisis financiero.

## Herramientas
- Python (yfinance, pandas, sqlite3)
- SQL (SQLite)

## Qué hace este proyecto
- Descarga datos financieros reales de las 35 empresas del IBEX 35
- Crea una base de datos SQLite con dos tablas: empresas e histórico de precios
- Ejecuta consultas SQL de análisis financiero real

## Consultas incluidas
- Top 10 empresas por Market Cap
- Análisis agregado por sector (márgenes, PER, capitalización)
- Empresas con buenos fundamentales (PER < 30, ROE > 10%, Margen > 10%)
- Empresas más endeudadas (Deuda/EBITDA > 3)
- Empresas con más caja relativa a su capitalización

## Conclusiones principales
- La Banca domina el IBEX con 367B€ de capitalización y margen neto medio del 32%
- Inditex es la empresa con mejores fundamentales del índice
- Telefónica y Cellnex presentan margen neto negativo y deuda elevada
- Las SOCIMIs (Colonial, Merlin) muestran márgenes artificialmente altos por su estructura fiscal

## Cómo ejecutarlo

```bash
pip install yfinance pandas
python database.py   # crea y carga la base de datos
python queries.py    # ejecuta las consultas
```

## Estructura
```
ibex35-database/
├── database.py      ← crea la BD y carga los datos
├── queries.py       ← consultas SQL de análisis
├── data/            ← base de datos SQLite (no incluida en el repo)
└── README.md
```