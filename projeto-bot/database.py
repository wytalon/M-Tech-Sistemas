import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import json

# Ajuste EXATAMENTE com seus dados
DB_CONFIG = {
    "dbname": "chatbot",
    "user": "postgres",
    "password": "cs-martins2",
    "host": "127.0.0.1",
    "port": "5433"
}

# Inicializamos como None para evitar o NameError
postgreSQL_pool = None

def init_pool():
    global postgreSQL_pool
    if postgreSQL_pool is None:
        try:
            print(f"Tentando conectar ao banco '{DB_CONFIG['dbname']}' no host '{DB_CONFIG['host']}'...")
            postgreSQL_pool = psycopg2.pool.SimpleConnectionPool(1, 10, **DB_CONFIG)
            print("Conexão com o PostgreSQL bem-sucedida!")
        except Exception as e:
            print("\n--- ERRO DE CONEXÃO COM O BANCO ---")
            print(f"Detalhe: {e}")
            print("-----------------------------------\n")
            raise e

def get_db_connection():
    # Garante que o pool existe antes de pedir uma conexão
    init_pool()
    return postgreSQL_pool.getconn()

def release_db_connection(conn):
    if postgreSQL_pool:
        postgreSQL_pool.putconn(conn)

def get_user_session(phone_number):
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            query = "SELECT current_state, context_data FROM chatbot_sessions WHERE phone_number = %s"
            cursor.execute(query, (phone_number,))
            return cursor.fetchone()
    finally:
        release_db_connection(conn)

def save_session(phone_number, state, context=None):
    conn = get_db_connection()
    try:
        # O 'with conn' garante o commit ao final do bloco
        with conn:
            with conn.cursor() as cursor:
                query = """
                INSERT INTO chatbot_sessions (phone_number, current_state, context_data)
                VALUES (%s, %s, %s)
                ON CONFLICT (phone_number) 
                DO UPDATE SET 
                    current_state = EXCLUDED.current_state,
                    context_data = chatbot_sessions.context_data || EXCLUDED.context_data,
                    updated_at = CURRENT_TIMESTAMP;
                """
                # Convertemos o dicionário para string JSON caso o adaptador falhe
                json_context = json.dumps(context or {})
                cursor.execute(query, (phone_number, state, json_context))
        print(f"DEBUG: Dados gravados para {phone_number}")
    except Exception as e:
        print(f"ERRO AO SALVAR NO BANCO: {e}")
    finally:
        release_db_connection(conn)