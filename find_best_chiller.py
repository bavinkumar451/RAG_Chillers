import google.generativeai as genai
from docx import Document

GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

doc = Document(r"Report\MASTER_CHILLER_DATABASE.docx")
master_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

model = genai.GenerativeModel('models/gemini-2.5-flash')

question = "Which chiller is the most profitable (highest COP, best efficiency, lowest energy consumption)? Compare all 8 chillers and rank them."

prompt = f"""You are a senior OEM-grade HVAC chiller performance engineer.

MASTER DATABASE:
{master_content}

Question: {question}

Analyze all 8 chillers (SAT1_CHL_02, 03, 04, 05, 06, 07, 1A, 1B) and provide:

1. RANKING by profitability/efficiency (best to worst)
2. COP VALUES for each chiller
3. KEY EFFICIENCY METRICS
4. MOST PROFITABLE CHILLER with justification

Answer:"""

print("Analyzing all 8 chillers for profitability...\n")
print("="*80)
response = model.generate_content(prompt)
with open('most_profitable_chiller_analysis.txt', 'w', encoding='utf-8') as f:
    f.write(response.text)
print(response.text.encode('ascii', 'ignore').decode('ascii'))
print("="*80)
print("\nFull analysis saved to: most_profitable_chiller_analysis.txt")
