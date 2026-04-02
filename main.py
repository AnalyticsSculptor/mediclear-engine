from src.agents.vision_agent import extract_patient_data_from_image
from src.agents.compliance_auditor import run_compliance_audit

def start_full_audit_pipeline(image_path):
    print("🚀 STARTING MEDICLEAR MULTI-MODAL AUDIT...")
    
    # Step 1: Vision Extraction
    text_data_path = extract_patient_data_from_image(image_path)
    
    # Step 2: Graph Compliance Check
    run_compliance_audit(text_data_path)

if __name__ == "__main__":
    # Point this to your PNG file
    start_full_audit_pipeline("data/test_claims/prescription_001.png")