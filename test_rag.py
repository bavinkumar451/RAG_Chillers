import google.generativeai as genai
from docx import Document

GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

# Load master database
doc = Document(r"Report\MASTER_CHILLER_DATABASE.docx")
master_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

# Initialize model
model = genai.GenerativeModel('models/gemini-2.5-flash')

# Test query
question = "What is the overall performance of SAT1_CHL_06?"

prompt = f"""You are a senior OEM-grade HVAC chiller performance engineer.

MASTER DATABASE:
{master_content}

Question: {question}

Provide analysis with:
1. TYPICAL OPERATING BEHAVIOR
2. KEY INEFFICIENCIES  
3. MOST IMPORTANT ENGINEERING INSIGHT

Answer:"""

print(f"Query: {question}\n")
print("="*80)
response = model.generate_content(prompt)
print(response.text)
print("="*80)
