import psycopg2
import faker
import random
import os
import ssl
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Configuration ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "consultants_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "")
DB_PORT = os.getenv("DB_PORT", "5432")
SSL_MODE = "require"  # Required for Azure

NUM_CONSULTANTS = 50
SKILLS_LIST = [
    "Python", "Java", "Azure", "AWS", "Kubernetes", "Terraform",
    "React", "Node.js", "Project Management", "Data Analysis",
    "Machine Learning", "Cybersecurity", "Go", "SQL"
]

# Initialize Faker
fake = faker.Faker()

def test_database_connection(host, port, user, password, dbname):
    """Test connection to a specific database."""
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            sslmode=SSL_MODE,
            connect_timeout=5  # 5 seconds timeout
        )
        conn.close()
        return True
    except psycopg2.OperationalError as e:
        print(f"  {dbname}: {str(e).strip()}")
        return False

def get_connection():
    """Create a connection to the PostgreSQL database."""
    print(f"Attempting to connect to database '{DB_NAME}'...")
    
    # First try with the specified database
    if test_database_connection(DB_HOST, DB_PORT, DB_USER, DB_PASS, DB_NAME):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASS,
                dbname=DB_NAME,
                sslmode=SSL_MODE
            )
            print("Successfully connected to the database!")
            return conn
        except Exception as e:
            print(f"Connection failed: {e}")
    
    # If that fails, try the default 'postgres' database
    print("\nTrying default 'postgres' database...")
    if test_database_connection(DB_HOST, DB_PORT, DB_USER, DB_PASS, "postgres"):
        print("\nThe 'postgres' database is accessible. You might need to create your database first.")
        print("To create a new database, connect to the 'postgres' database and run:")
        print(f"  CREATE DATABASE {DB_NAME};")
        print("\nOr use the default 'postgres' database by changing DB_NAME in your .env file.")
    
    print("\nConnection failed. Please check:")
    print("1. Database name is correct")
    print("2. Your IP is allowed in Azure Portal's firewall settings")
    print("3. Database server is running")
    print(f"\nConnection string: postgresql://{DB_USER}:***@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={SSL_MODE}")
    return None

def create_tables(conn):
    """Creates the consultants and skills tables."""
    if conn is None:
        print("No database connection available.")
        return
        
    with conn.cursor() as cur:
        try:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS consultants (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    bio TEXT,
                    years_of_experience INT
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS consultant_skills (
                    id SERIAL PRIMARY KEY,
                    consultant_id INT REFERENCES consultants(id) ON DELETE CASCADE,
                    skill VARCHAR(100) NOT NULL,
                    proficiency_level INT CHECK (proficiency_level BETWEEN 1 AND 5)
                );
            """)
            conn.commit()
            print("Successfully created tables!")
        except Exception as e:
            print(f"Error creating tables: {e}")
            conn.rollback()

def generate_sample_data(conn):
    """Generate sample consultant data for testing."""
    if conn is None:
        print("No database connection available.")
        return
        
    sample_consultants = [
        ("Alice Johnson", "alice.johnson@example.com", "Full-stack developer with expertise in web technologies", 5),
        ("Bob Smith", "bob.smith@example.com", "Data scientist specializing in machine learning", 7),
        ("Carol Davis", "carol.davis@example.com", "DevOps engineer with cloud expertise", 4),
        ("David Wilson", "david.wilson@example.com", "Mobile app developer", 6),
        ("Eve Brown", "eve.brown@example.com", "AI/ML researcher and consultant", 8)
    ]
    
    sample_skills = [
        (1, "Python", 5), (1, "JavaScript", 4), (1, "React", 4),
        (2, "Python", 5), (2, "Machine Learning", 5), (2, "SQL", 4),
        (3, "Docker", 5), (3, "Kubernetes", 4), (3, "AWS", 5),
        (4, "Swift", 5), (4, "Kotlin", 4), (4, "React Native", 3),
        (5, "Python", 5), (5, "TensorFlow", 5), (5, "PyTorch", 4)
    ]
    
    with conn.cursor() as cur:
        try:
            # Insert consultants
            for consultant in sample_consultants:
                cur.execute(
                    "INSERT INTO consultants (name, email, bio, years_of_experience) VALUES (%s, %s, %s, %s)",
                    consultant
                )
            
            # Insert skills
            for skill in sample_skills:
                cur.execute(
                    "INSERT INTO consultant_skills (consultant_id, skill, proficiency_level) VALUES (%s, %s, %s)",
                    skill
                )
            
            conn.commit()
            print("Successfully generated sample data!")
            print(f"Added {len(sample_consultants)} consultants and {len(sample_skills)} skills")
            
        except Exception as e:
            print(f"Error generating sample data: {e}")
            conn.rollback()

def main():
    # Test the connection
    conn = get_connection()
    if conn:
        create_tables(conn)
        generate_sample_data(conn)
        conn.close()

if __name__ == "__main__":
    main()