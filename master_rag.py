import google.generativeai as genai
from docx import Document

GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

class MasterChillerRAG:
    def __init__(self, master_db_path):
        self.master_db_path = master_db_path
        self.master_content = ""
        # Try different model names
        model_names = [
            'models/gemini-2.5-flash',
            'models/gemini-2.5-pro',
            'models/gemini-flash-latest',
            'models/gemini-pro-latest'
        ]
        
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                print(f"Using model: {model_name}")
                break
            except Exception as e:
                continue
        else:
            print("ERROR: Could not initialize any model. Check API key.")
            print("Visit: https://aistudio.google.com/app/apikey")
            exit(1)
        
        print("Master Chiller RAG System Initialized!")
    
    def load_master_db(self):
        print("\nLoading Master Database...")
        doc = Document(self.master_db_path)
        self.master_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        print(f"[OK] Loaded {len(self.master_content)} characters from master database")
    
    def query(self, question):
        print(f"\n{'='*80}")
        print(f"QUERY: {question}")
        print(f"{'='*80}\n")
        
        prompt = f"""You are a senior OEM-grade HVAC chiller performance engineer analyzing Sydney Airport BMS data.

CRITICAL RULES:
- Do NOT invent data
- Do NOT assume missing sensors
- Do NOT give generic HVAC tips
- Always explain relationships between signals
- Think like a chiller OEM performance engineer

MASTER DATABASE - Sydney Airport Chillers Engineering Analysis:
{self.master_content}

Question: {question}

Provide detailed engineering analysis including:
1. TYPICAL OPERATING BEHAVIOR
2. KEY INEFFICIENCIES
3. MOST IMPORTANT ENGINEERING INSIGHT

Use specific metrics, COP values, temperatures, and flow rates from the database.

Answer:"""
        
        print("Generating analysis...")
        response = self.model.generate_content(prompt)
        return response.text

def main():
    master_db = r"c:\Users\bavin\Desktop\Chiller Project\Report\MASTER_CHILLER_DATABASE.docx"
    
    rag = MasterChillerRAG(master_db)
    rag.load_master_db()
    
    print("\n" + "="*80)
    print("MASTER CHILLER RAG SYSTEM - Ready")
    print("="*80)
    
    while True:
        question = input("\nYour question (or 'exit'): ").strip()
        
        if question.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye!")
            break
        
        if not question:
            continue
        
        try:
            answer = rag.query(question)
            print("\n" + "="*80)
            print("ENGINEERING ANALYSIS:")
            print("="*80)
            print(answer)
            print("="*80)
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()
