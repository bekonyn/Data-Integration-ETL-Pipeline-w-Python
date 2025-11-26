import pandas as pd
from sqlalchemy import create_engine, text
import sys
import os

# --- Configuration ---
DB_NAME = 'university.db'  # Local SQLite database file
CSV_FILE = 'universitycourses.csv'
TABLE_NAME = 'university_courses'

def run_etl():
    print(f"🚀 Starting ETL Pipeline...")
    
    # 1. Connection String (SQLite for simplicity, no server needed)
    # In real life: f"mssql+pyodbc://{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server"
    engine = create_engine(f'sqlite:///{DB_NAME}')

    # 2. Extract (Read CSV)
    try:
        if not os.path.exists(CSV_FILE):
            raise FileNotFoundError(f"Source file '{CSV_FILE}' not found.")
            
        print(f"📖 Reading data from {CSV_FILE}...")
        df = pd.read_csv(CSV_FILE)
        print(f"✅ Extracted {len(df)} rows.")
        
    except Exception as e:
        print(f"❌ EXTRACT ERROR: {e}")
        sys.exit(1) # Stop the script

    # 3. Load (Write to DB)
    try:
        print(f"💾 Loading data into table '{TABLE_NAME}'...")
        # if_exists='replace' drops the table if it exists and creates new one
        df.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
        print("✅ Data Loaded Successfully.")
        
    except Exception as e:
        print(f"❌ LOAD ERROR: {e}")
        sys.exit(1)

    # 4. Analysis (The "Business Need")
    # Scenario: The Dean wants to know which Departments have the highest workload (Total Credits)
    # to allocate budget for Teaching Assistants.
    try:
        print("\n📊 Running Business Analysis Query...")
        
        business_query = """
        SELECT 
            Department, 
            COUNT(CourseID) as Course_Count, 
            SUM(Credits) as Total_Credits
        FROM university_courses
        GROUP BY Department
        HAVING SUM(Credits) > 3
        ORDER BY Total_Credits DESC;
        """
        
        # Execute query and load into new dataframe for display
        with engine.connect() as conn:
            result_df = pd.read_sql(text(business_query), conn)
        
        print("\n--- 💰 BUDGET ALLOCATION REPORT (Depts with >3 Credits) ---")
        print(result_df.to_string(index=False))
        print("----------------------------------------------------------")
        
    except Exception as e:
        print(f"❌ QUERY ERROR: {e}")

if __name__ == "__main__":
    run_etl()