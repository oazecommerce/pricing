from google.cloud import bigquery
import os
import json

# Configurações
PROJECT_ID = "oaz-bigquery"  # ID do projeto GCP
DATASET_ID = "pricing_intelligence"  # Nome do dataset
TABLE_ID = "dim_products"  # Tabela de produtos
JSONL_FILE_DEFAULT = "../scrapers/maria_filo/mariafilo_data.jsonl"

def load_data_to_bigquery(jsonl_file):
    # Instancia o cliente BigQuery
    try:
        client = bigquery.Client(project=PROJECT_ID)
    except Exception as e:
        print(f"Erro ao autenticar no GCP: {e}")
        print("Certifique-se de ter rodado 'gcloud auth application-default login' ou configurado GOOGLE_APPLICATION_CREDENTIALS.")
        return

    table_ref = client.dataset(DATASET_ID).table(TABLE_ID)

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        schema_update_options=[
            bigquery.SchemaUpdateOption.ALLOW_FIELD_ADDITION,
        ],
    )

    print(f"Carregando dados de {jsonl_file} para {DATASET_ID}.{TABLE_ID}...")

    if not os.path.exists(jsonl_file):
        print(f"Erro: Arquivo {jsonl_file} não encontrado.")
        return

    # Validar e filtrar dados antes de carregar
    required_fields = ['product_id', 'competitor_id', 'name', 'url']
    valid_records = []
    invalid_records = []
    
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            try:
                record = json.loads(line)
                
                # Verificar campos obrigatórios
                missing_fields = []
                for field in required_fields:
                    if not record.get(field):
                        missing_fields.append(field)
                
                if missing_fields:
                    invalid_records.append({
                        'line': line_num,
                        'product_id': record.get('product_id', 'N/A'),
                        'missing_fields': missing_fields,
                        'error': f"Campos obrigatórios vazios: {', '.join(missing_fields)}"
                    })
                else:
                    valid_records.append(record)
                    
            except json.JSONDecodeError as e:
                invalid_records.append({
                    'line': line_num,
                    'error': f"JSON inválido: {str(e)}"
                })
    
    # Relatório de validação
    print(f"\n{'='*60}")
    print(f"📊 Relatório de Validação")
    print(f"{'='*60}")
    print(f"Total de registros: {len(valid_records) + len(invalid_records)}")
    print(f"✅ Válidos: {len(valid_records)}")
    print(f"❌ Inválidos: {len(invalid_records)}")
    
    if invalid_records:
        print(f"\n⚠️  Registros com erro (primeiros 10):")
        for rec in invalid_records[:10]:
            print(f"  Linha {rec['line']}: {rec['error']}")
        
        # Salvar log de erros
        error_log = jsonl_file.replace('.jsonl', '_errors.json')
        with open(error_log, 'w', encoding='utf-8') as f:
            json.dump(invalid_records, f, ensure_ascii=False, indent=2)
        print(f"\n📝 Log completo de erros salvo em: {error_log}")
    
    if not valid_records:
        print("\n❌ Nenhum registro válido para carregar!")
        return
    
    # Salvar apenas registros válidos em arquivo temporário
    temp_file = jsonl_file.replace('.jsonl', '_valid.jsonl')
    with open(temp_file, 'w', encoding='utf-8') as f:
        for record in valid_records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')
    
    print(f"\n🚀 Carregando {len(valid_records)} registros válidos...")
    
    # Carregar dados válidos
    with open(temp_file, "rb") as source_file:
        job = client.load_table_from_file(source_file, table_ref, job_config=job_config)

    job.result()  # Espera o job completar

    print(f"\n{'='*60}")
    print(f"✅ Carregamento concluído!")
    print(f"📊 {job.output_rows} linhas inseridas na tabela {DATASET_ID}.{TABLE_ID}")
    print(f"{'='*60}\n")
    
    # Limpar arquivo temporário
    if os.path.exists(temp_file):
        os.remove(temp_file)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Load data to BigQuery')
    parser.add_argument('--file', default=JSONL_FILE_DEFAULT, help='Path to JSONL file')
    args = parser.parse_args()
    
    load_data_to_bigquery(args.file)
