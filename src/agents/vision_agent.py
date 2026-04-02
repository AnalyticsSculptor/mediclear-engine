import os
import base64
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

load_dotenv(override=True)

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def extract_patient_data_from_image(image_path):
    print(f"👁️ Vision Agent: Scanning {image_path}...")
    
    # 1. Encode the image
    base64_image = encode_image(image_path)
    
    # 2. Initialize the LATEST Llama 4 Scout Vision model
    llm = ChatGroq(
        model_name="meta-llama/llama-4-scout-17b-16e-instruct",
        api_key=os.getenv("GROQ_API_KEY")
    )

    # 3. Create the Vision Message
    # Note: Llama 4 Scout is highly optimized for JSON extraction
    message = HumanMessage(
        content=[
            {"type": "text", "text": "Extract Patient Name, Age, Diagnosis, and Requested Medication. Output as a clean list."},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
            },
        ]
    )

    # 4. Invoke and Save
    response = llm.invoke([message])
    print("\n📋 EXTRACTED DATA:")
    print(response.content)
    
    temp_path = "data/test_claims/temp_vision_result.txt"
    with open(temp_path, "w") as f:
        f.write(response.content)
    
    return temp_path
if __name__ == "__main__":
    extract_patient_data_from_image("data/test_claims/prescription_001.png")