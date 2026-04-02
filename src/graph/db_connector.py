import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

# The override=True forces Python to ignore the terminal cache and read the fresh .env file!
load_dotenv(override=True)

def raw_diagnostic_test():
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USERNAME")
    pwd = os.getenv("NEO4J_PASSWORD")
    
    print(f"Diagnostic Ping targeting: {uri}")
    print(f"Using Username: {user}")  # This MUST say 'neo4j' now
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, pwd))
        driver.verify_connectivity()
        print("✅ RAW DRIVER SUCCESS: The server is online and credentials are correct!")
        
        records, summary, keys = driver.execute_query("RETURN 'Ping Successful' AS message")
        print(f"✅ QUERY SUCCESS: {records[0]['message']}")
        
        driver.close()
        
    except Exception as e:
        print("\n❌ THE REAL ERROR IS:")
        print(str(e))
        print("\n--- Diagnostic Complete ---")

if __name__ == "__main__":
    raw_diagnostic_test()