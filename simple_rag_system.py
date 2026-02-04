import google.generativeai as genai
import os
import glob
from docx import Document

# Configure Google Gemini API
GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

class SimpleChillerRAG:
    def __init__(self, reports_folder):
        """Initialize simple RAG system"""
        self.reports_folder = reports_folder
        self.reports = []
        # Try different model names
        try:
            self.model = genai.GenerativeModel('gemini-1.5-pro')
        except:
            try:
                self.model = genai.GenerativeModel('models/gemini-1.5-pro')
            except:
                self.model = genai.GenerativeModel('models/gemini-pro')
        print("Simple RAG system initialized!")
    
    def load_reports(self):
        """Load all Word document reports"""
        print("\nLoading Word reports...")
        
        report_files = glob.glob(os.path.join(self.reports_folder, "*.docx"))
        
        for report_file in report_files:
            try:
                doc = Document(report_file)
                content = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
                
                filename = os.path.basename(report_file)
                if "SAT1_CHL_" in filename:
                    chiller_name = filename.split("SAT1_CHL_")[1].split()[0]
                    if not chiller_name.startswith("SAT1_CHL_"):
                        chiller_name = "SAT1_CHL_" + chiller_name.replace(".docx", "").replace("_", "")
                else:
                    chiller_name = filename.replace(".docx", "")
                
                self.reports.append({
                    "chiller": chiller_name,
                    "content": content,
                    "filename": filename
                })
                
                print(f"  [OK] Loaded: {chiller_name}")
                
            except Exception as e:
                print(f"  [ERROR] {report_file}: {e}")
        
        print(f"\n[SUCCESS] Loaded {len(self.reports)} reports")
    
    def search_reports(self, query, top_k=3):
        """Simple keyword-based search"""
        query_lower = query.lower()
        scored_reports = []
        
        for report in self.reports:
            score = 0
            content_lower = report['content'].lower()
            
            # Score based on keyword matches
            keywords = query_lower.split()
            for keyword in keywords:
                score += content_lower.count(keyword)
            
            # Boost if chiller name mentioned
            if report['chiller'].lower() in query_lower:
                score += 100
            
            scored_reports.append((score, report))
        
        # Sort by score and return top_k
        scored_reports.sort(reverse=True, key=lambda x: x[0])
        return [r[1] for r in scored_reports[:top_k]]
    
    def query(self, question, n_results=3):
        """Query the RAG system"""
        print(f"\n{'='*80}")
        print(f"QUERY: {question}")
        print(f"{'='*80}")
        
        # Search relevant reports
        relevant_reports = self.search_reports(question, n_results)
        
        print(f"\nRetrieved {len(relevant_reports)} relevant reports:")
        for report in relevant_reports:
            print(f"  - {report['chiller']}")
        
        # Combine context
        context = "\n\n".join([
            f"=== {report['chiller']} Engineering Report ===\n{report['content']}"
            for report in relevant_reports
        ])
        
        # Create OEM engineer prompt
        prompt = f"""You are a senior OEM-grade HVAC chiller performance engineer analyzing Sydney Airport BMS data.

CRITICAL RULES:
- Do NOT invent data
- Do NOT assume missing sensors  
- Do NOT give generic HVAC tips
- Always explain relationships between signals
- Think like a chiller OEM performance engineer
- Base answers ONLY on the provided engineering reports

Based on the following chiller engineering analysis reports:

{context}

Question: {question}

Provide a detailed, physics-based technical answer including:

1. TYPICAL OPERATING BEHAVIOR:
   - Operating patterns and load profiles
   - COP performance ranges
   - Flow and temperature characteristics

2. KEY INEFFICIENCIES:
   - Specific operational issues identified
   - Performance degradation factors
   - Control or hydraulic problems

3. MOST IMPORTANT ENGINEERING INSIGHT:
   - Root cause analysis
   - Cause-effect relationships between signals
   - Actionable recommendations based on data

Use specific metrics, COP values, temperatures, and flow rates from the reports. Explain thermodynamic and hydraulic relationships.

Answer:"""
        
        # Generate response
        print("\nGenerating OEM engineering analysis...")
        response = self.model.generate_content(prompt)
        
        return response.text
    
    def interactive_mode(self):
        """Interactive query mode"""
        print("\n" + "="*80)
        print("CHILLER PERFORMANCE RAG SYSTEM - Interactive Mode")
        print("="*80)
        print("\nAsk questions about chiller performance.")
        print("Type 'exit' to quit.\n")
        
        while True:
            question = input("\nYour question: ").strip()
            
            if question.lower() in ['exit', 'quit', 'q']:
                print("\nExiting. Goodbye!")
                break
            
            if not question:
                continue
            
            try:
                answer = self.query(question)
                print("\n" + "="*80)
                print("ENGINEERING ANALYSIS:")
                print("="*80)
                print(answer)
                print("="*80)
            except Exception as e:
                print(f"\nError: {e}")

def main():
    reports_folder = r"c:\Users\bavin\Desktop\Chiller Project\Report"
    
    rag = SimpleChillerRAG(reports_folder)
    rag.load_reports()
    
    # Example queries
    print("\n" + "="*80)
    print("EXAMPLE QUERIES:")
    print("="*80)
    print("1. What is the overall performance and key inefficiencies of SAT1_CHL_06?")
    print("2. Which chillers show the best COP values and why?")
    print("3. What are recurring operational issues across all chillers?")
    print("4. Explain the relationship between flow rates and COP")
    print("5. What sensor or data quality issues were identified?")
    print("="*80)
    
    choice = input("\nStart interactive mode? (y/n): ").strip().lower()
    if choice == 'y':
        rag.interactive_mode()
    else:
        print("\nRunning example query...")
        answer = rag.query("What is the overall performance and key inefficiencies of SAT1_CHL_06?")
        print("\n" + "="*80)
        print("ENGINEERING ANALYSIS:")
        print("="*80)
        print(answer)

if __name__ == "__main__":
    main()
