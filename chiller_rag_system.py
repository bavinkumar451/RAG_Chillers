import chromadb
from chromadb.config import Settings
import google.generativeai as genai
import os
import glob
from docx import Document

# Configure Google Gemini API
GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

class ChillerRAG:
    def __init__(self, reports_folder):
        """Initialize RAG system with ChromaDB"""
        self.reports_folder = reports_folder
        
        # Initialize ChromaDB client
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="chiller_reports",
            metadata={"description": "Chiller performance analysis reports"}
        )
        
        # Initialize Gemini model
        self.model = genai.GenerativeModel('gemini-pro')
        
        print("RAG system initialized successfully!")
    
    def load_reports(self):
        """Load all Word document reports into ChromaDB"""
        print("\nLoading Word reports into ChromaDB...")
        
        # Get all Word files
        report_files = glob.glob(os.path.join(self.reports_folder, "*.docx"))
        
        documents = []
        metadatas = []
        ids = []
        
        for idx, report_file in enumerate(report_files):
            try:
                # Read Word document
                doc = Document(report_file)
                
                # Extract all text from paragraphs
                content = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
                
                # Extract metadata from filename
                filename = os.path.basename(report_file)
                
                # Extract chiller name from filename
                if "SAT1_CHL_" in filename:
                    chiller_name = filename.split("SAT1_CHL_")[1].split()[0]
                    if not chiller_name.startswith("SAT1_CHL_"):
                        chiller_name = "SAT1_CHL_" + chiller_name.replace(".docx", "").replace("_", "")
                else:
                    chiller_name = filename.replace(".docx", "")
                
                documents.append(content)
                metadatas.append({
                    "chiller": chiller_name,
                    "filename": filename,
                    "source": "engineering_report"
                })
                ids.append(f"report_{idx}")
                
                print(f"  Loaded: {chiller_name}")
                
            except Exception as e:
                print(f"  Error loading {report_file}: {e}")
        
        # Add to ChromaDB
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"\n✓ Successfully loaded {len(documents)} reports into ChromaDB")
        else:
            print("\n✗ No reports found!")
    
    def query(self, question, n_results=3):
        """Query the RAG system"""
        print(f"\nQuery: {question}")
        print("-" * 80)
        
        # Retrieve relevant documents from ChromaDB
        results = self.collection.query(
            query_texts=[question],
            n_results=n_results
        )
        
        # Extract documents and metadata
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]
        
        print(f"\nRetrieved {len(documents)} relevant reports:")
        for meta in metadatas:
            print(f"  - {meta['chiller']}")
        
        # Combine context
        context = "\n\n".join([
            f"=== {metadatas[i]['chiller']} Engineering Report ===\n{doc}"
            for i, doc in enumerate(documents)
        ])
        
        # Create prompt for Gemini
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

Provide a detailed, physics-based technical answer. Include:
1. Typical operating behavior observed
2. Key inefficiencies identified
3. Most important engineering insight
4. Specific metrics, COP values, and operational patterns from the reports
5. Cause-effect relationships between signals (flow, temperature, COP)

Answer:"""
        
        # Generate response using Gemini
        print("\nGenerating response...")
        response = self.model.generate_content(prompt)
        
        return response.text
    
    def interactive_mode(self):
        """Interactive query mode"""
        print("\n" + "="*80)
        print("CHILLER PERFORMANCE RAG SYSTEM - Interactive Mode")
        print("="*80)
        print("\nType your questions about chiller performance.")
        print("Type 'exit' to quit.\n")
        
        while True:
            question = input("\nYour question: ").strip()
            
            if question.lower() in ['exit', 'quit', 'q']:
                print("\nExiting RAG system. Goodbye!")
                break
            
            if not question:
                continue
            
            try:
                answer = self.query(question)
                print("\n" + "="*80)
                print("ANSWER:")
                print("="*80)
                print(answer)
                print("="*80)
            except Exception as e:
                print(f"\nError: {e}")

def main():
    # Initialize RAG system
    reports_folder = r"c:\Users\bavin\Desktop\Chiller Project\Report"
    
    rag = ChillerRAG(reports_folder)
    
    # Load reports
    rag.load_reports()
    
    # Example queries
    print("\n" + "="*80)
    print("EXAMPLE QUERIES")
    print("="*80)
    
    example_questions = [
        "What is the overall performance and efficiency of SAT1_CHL_06?",
        "Which chillers show the best COP values and why?",
        "What are the key operational issues and inefficiencies across all chillers?",
        "Explain the relationship between flow rates and COP for SAT1_CHL_04",
        "What sensor or data quality issues were identified?"
    ]
    
    for question in example_questions:
        print(f"\n{question}")
    
    print("\n" + "="*80)
    
    # Start interactive mode
    choice = input("\nStart interactive mode? (y/n): ").strip().lower()
    if choice == 'y':
        rag.interactive_mode()
    else:
        # Run one example query
        print("\nRunning example query...")
        answer = rag.query("What is the overall performance and key inefficiencies of SAT1_CHL_06?")
        print("\n" + "="*80)
        print("ANSWER:")
        print("="*80)
        print(answer)

if __name__ == "__main__":
    main()
