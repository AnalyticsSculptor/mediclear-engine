import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_neo4j import Neo4jGraph

# 1. Setup Environment
load_dotenv(override=True)

def run_compliance_audit(patient_data_path):
    # 2. Load the Patient Record
    if not os.path.exists(patient_data_path):
        print(f"❌ Error: Patient file not found at {patient_data_path}")
        return

    with open(patient_data_path, 'r') as f:
        patient_record = f.read()
    
    print("\n" + "="*50)
    print("🔍 STEP 1: ANALYZING PATIENT RECORD")
    print("="*50)
    print(patient_record)

    # 3. Connect to the Neo4j 'Brain' (Instance: 90bc86cf)
    print("\n🔗 STEP 2: CONNECTING TO KNOWLEDGE GRAPH...")
    try:
        graph = Neo4jGraph(
            url=os.getenv("NEO4J_URI"),
            username=os.getenv("NEO4J_USERNAME"),
            password=os.getenv("NEO4J_PASSWORD"),
            database="90bc86cf" 
        )
        # Force a refresh to get the latest labels (Diagnosis, Medication, etc.)
        graph.refresh_schema()
        schema_info = graph.schema
    except Exception as e:
        print(f"❌ Database Connection Failed: {e}")
        return

    # 4. Initialize the Auditor LLM (Llama 3.3 or Llama 4 Scout)
    llm = ChatGroq(
        temperature=0, 
        model_name="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    )

    # 5. Agentic Reasoning: Generate the Cypher Query
    print("\n🧠 STEP 3: GENERATING GRAPH TRAVERSAL QUERY...")
    
    # We use a 'Thinking Template' to prevent the "Variable not defined" error
    prompt = f"""
    You are a Medical Compliance Auditor. 
    Compare the Patient Record below against the Clinical Protocols in the Neo4j Graph.

    PATIENT RECORD:
    {patient_record}

    GRAPH SCHEMA (AVAILABLE LABELS):
    {schema_info}

    STRICT INSTRUCTIONS:
    1. Write a Cypher query to find a match between the Patient's Diagnosis and the Policy.
    2. Use 'id CONTAINS' for the diagnosis to handle variations (e.g., 'Acute Asthma' matching 'Asthma').
    3. IMPORTANT: Every variable you RETURN must be defined in your MATCH.
    4. If you use (d:Diagnosis), you must RETURN d.
    5. Wrap labels with spaces in backticks: `Medical condition`.
    6. Provide ONLY the Cypher query. No preamble.

    EXAMPLE FORMAT:
    MATCH (p:Patient)-[:HAS_DIAGNOSIS]->(d:Diagnosis) 
    WHERE d.id CONTAINS 'Asthma' 
    RETURN d LIMIT 1
    """

    response = llm.invoke(prompt).content.strip()
    
    # Clean the output
    cypher_query = response.replace("```cypher", "").replace("```", "").strip()
    print(f"Generated Cypher: {cypher_query}")

    # 6. Execute the Audit & Deliver Verdict
    print("\n⚖️ STEP 4: DELIVERING VERDICT")
    print("-" * 30)
    
    try:
        results = graph.query(cypher_query)
        
        if results:
            print("✅ VERDICT: CLAIM APPROVED")
            print("REASON: Automated Graph Analysis confirmed the patient meets the clinical criteria stored in the Knowledge Graph.")
            print(f"MATCHED DATA: {results[0]}")
        else:
            print("❌ VERDICT: CLAIM DENIED / PENDING")
            print("REASON: No direct match found in the database. The requested treatment does not align with the stored clinical protocol.")
            
            # DEBUG: Show what is actually in the database to help the developer
            print("\n[DEBUG] Database Content Check:")
            debug_res = graph.query("MATCH (n) RETURN labels(n) as Type, n.id as Name LIMIT 3")
            print(f"Found in Graph: {debug_res}")
            
    except Exception as e:
        print(f"⚠️ Query Execution Error: {str(e)}")
        print("Tip: The AI likely tried to use a variable it didn't define. Re-running the script often fixes this.")

if __name__ == "__main__":
    # Ensure the vision agent has created this file first!
    target_file = "data/test_claims/temp_vision_result.txt"
    run_compliance_audit(target_file)