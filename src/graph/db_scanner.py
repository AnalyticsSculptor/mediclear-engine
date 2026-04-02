import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv(override=True)

def scan_databases():
    print("Bypassing LangChain to scan raw Neo4j System...")
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USERNAME")
    pwd = os.getenv("NEO4J_PASSWORD")
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, pwd))
        
        # We explicitly target the 'system' database to run administrative commands
        records, _, _ = driver.execute_query(
            "SHOW DATABASES YIELD name, currentStatus", 
            database_="system"
        )
        
        print("\n--- DATABASE SCAN RESULTS ---")
        for r in records:
            print(f"Database Name: '{r['name']}' | Status: {r['currentStatus']}")
        print("-----------------------------\n")
        
        driver.close()
    except Exception as e:
        print(f"Scan failed: {e}")

if __name__ == "__main__":
    scan_databases()