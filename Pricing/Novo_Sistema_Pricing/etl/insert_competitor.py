from google.cloud import bigquery
from datetime import datetime

# Configurações
PROJECT_ID = "oaz-bigquery"
DATASET_ID = "pricing_intelligence"
TABLE_ID = "dim_competitors"

def insert_competitor(competitor_id, competitor_name, base_url, segment):
    client = bigquery.Client(project=PROJECT_ID)
    table_ref = client.dataset(DATASET_ID).table(TABLE_ID)
    
    # Verificar se já existe
    query = f"""
        SELECT competitor_id FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        WHERE competitor_id = '{competitor_id}'
    """
    results = client.query(query).result()
    
    if list(results):
        print(f"Competidor {competitor_id} já existe.")
        return

    rows_to_insert = [
        {
            "competitor_id": competitor_id,
            "competitor_name": competitor_name,
            "base_url": base_url,
            "market_segment": segment,
            "active": True,
            "created_at": datetime.now().isoformat()
        }
    ]

    errors = client.insert_rows_json(table_ref, rows_to_insert)
    
    if errors == []:
        print(f"Competidor {competitor_name} inserido com sucesso.")
    else:
        print(f"Erros ao inserir: {errors}")

if __name__ == "__main__":
    # Inserir Animale
    insert_competitor(
        competitor_id="ANIMALE",
        competitor_name="Animale",
        base_url="https://www.animale.com.br",
        segment="Premium Fashion"
    )
    
    # Garantir que Maria Filó também esteja lá (caso não esteja)
    insert_competitor(
        competitor_id="MARIAFILO",
        competitor_name="Maria Filó",
        base_url="https://www.mariafilo.com.br",
        segment="Premium Fashion"
    )

    # Inserir Farm Rio
    insert_competitor(
        competitor_id="FARMRIO",
        competitor_name="Farm Rio",
        base_url="https://www.farmrio.com.br",
        segment="Premium Fashion"
    )

    # Inserir Shoulder
    insert_competitor(
        competitor_id="SHOULDER",
        competitor_name="Shoulder",
        base_url="https://www.shoulder.com.br",
        segment="Premium Fashion"
    )
