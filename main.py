from fastapi import FastAPI, UploadFile, File
import pandas as pd
import psycopg2
import os
import json

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    return psycopg2.connect(DATABASE_URL)

@app.post("/import_csv")
async def import_csv(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)
    return insert_dataframe(df)

@app.post("/import_json")
async def import_json(file: UploadFile = File(...)):
    data = json.load(file.file)
    df = pd.DataFrame(data)
    return insert_dataframe(df)

def insert_dataframe(df: pd.DataFrame):
    conn = get_connection()
    cur = conn.cursor()

    for _, row in df.iterrows():
        cur.execute("""
            INSERT INTO relatorio_congregacao 
            (congregacao, area, mes, ano, matriculados_total, dirigente, vice_dirigente,
             secretaria, vice_secretaria, adultos, jovens, adolescentes, criancas,
             conversoes_total, batismos, renovos, curas_divinas, literatura_distribuida)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row['congregacao'], row['area'], row['mes'], int(row['ano']),
            int(row['matriculados_total']), int(row['dirigente']), int(row['vice_dirigente']),
            int(row['secretaria']), int(row['vice_secretaria']), int(row['adultos']),
            int(row['jovens']), int(row['adolescentes']), int(row['criancas']),
            int(row['conversoes_total']), int(row['batismos']), int(row['renovos']),
            int(row['curas_divinas']), int(row['literatura_distribuida'])
        ))
    
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "sucesso", "linhas_importadas": len(df)}
