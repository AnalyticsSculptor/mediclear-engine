import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_neo4j import Neo4jGraph
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_core.documents import Document

# Force reload the environment variables
load_dotenv(override=True)

def ingest_policy_to_graph(file_path):
    print(f"Reading policy document: {file_path}")
    
    # 1. Read the raw text file
    with open(file_path, 'r') as file:
        text = file.read()
    
    docs = [Document(page_content=text)]
    
    # 2. Connect to Neo4j (using your exact database ID)
    print("Connecting to Neo4j...")
    graph = Neo4jGraph(
        url=os.getenv("NEO4J_URI"),
        username=os.getenv("NEO4J_USERNAME"),
        password=os.getenv("NEO4J_PASSWORD"),
        database="90bc86cf"  # Your discovered database name
    )
    
    # 3. Initialize the Groq LLM (Llama 3 70B for high-accuracy extraction)
    print("Waking up the Groq Llama-3 Extraction Agent...")
    llm = ChatGroq(
        temperature=0, 
        model_name="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    # 4. Transform the raw text into Graph Nodes and Edges
    print("Extracting medical entities and rules... (This might take a few seconds)")
    # Force the AI to use consistent medical labels
    llm_transformer = LLMGraphTransformer(
        llm=llm,
        allowed_nodes=["Patient", "Diagnosis", "Medication", "Policy"],
        allowed_relationships=["HAS_DIAGNOSIS", "REQUIRES_APPROVAL", "APPROVED_FOR"]
    )
    graph_documents = llm_transformer.convert_to_graph_documents(docs)
    
    # 5. Push the extracted logic directly into Neo4j
    print("Loading AI-extracted graph into the database...")
    graph.add_graph_documents(graph_documents)
    
    print("✅ SUCCESS: Policy fully ingested into the Graph Database!")

if __name__ == "__main__":
    policy_path = "data/raw_policies/asthma_policy.txt"
    ingest_policy_to_graph(policy_path)