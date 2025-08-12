# db_tools.py

import psycopg2
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Database Configuration ---
# These should be loaded from environment variables in a real deployment
DB_HOST = os.getenv("DB_HOST", "your_azure_db_host.postgres.database.azure.com")
DB_NAME = os.getenv("DB_NAME", "consultants_db")
DB_USER = os.getenv("DB_USER", "your_user")
DB_PASS = os.getenv("DB_PASS", "your_password")
DB_SSLMODE = os.getenv("DB_SSLMODE", "require") # Azure requires SSL

def find_consultants_by_skill(skill: str) -> str:
    """
    Finds consultants from the database who have a specific skill.

    Args:
        skill (str): The skill to search for (e.g., 'Python', 'Azure').

    Returns:
        str: A JSON string containing a list of matching consultants or an error message.
    """
    print(f"Tool called: Searching for consultants with skill '{skill}'...")

    query = """
        SELECT c.name, c.email, c.years_of_experience, c.bio
        FROM consultants c
        JOIN consultant_skills cs ON c.id = cs.consultant_id
        WHERE cs.skill = %s;
    """
    try:
        print(f"Connecting to database: host={DB_HOST}, dbname={DB_NAME}, user={DB_USER}, sslmode={DB_SSLMODE}")
        # Use connection string format to avoid parameter issues
        conn_string = f"host={DB_HOST} dbname={DB_NAME} user={DB_USER} password={DB_PASS} sslmode={DB_SSLMODE}"
        conn = psycopg2.connect(conn_string)
        print("Database connection successful!")
        with conn.cursor() as cur:
            cur.execute(query, (skill,))
            results = cur.fetchall()
            
            if not results:
                return json.dumps({"message": f"No consultants found with the skill: {skill}"})

            consultants_list = []
            for row in results:
                consultants_list.append({
                    "name": row[0],
                    "email": row[1],
                    "experience_years": row[2],
                    "bio": row[3]
                })
            
            return json.dumps(consultants_list, indent=2)

    except Exception as e:
        print(f"Database error: {e}")
        return json.dumps({"error": f"An error occurred while querying the database: {e}"})
    finally:
        if 'conn' in locals() and conn is not None:
            conn.close()

