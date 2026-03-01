"""
Arduino Code Generator with RAG + LangChain + LangGraph + Groq
Complete integration of all technologies
"""

import os
from dotenv import load_dotenv
from groq import Groq
from rag_engine import ArduinoRAG
from langgraph_workflow import ArduinoWorkflow

load_dotenv()


class ArduinoCodeGenerator:
    """
    Complete Arduino Code Generator
    - Uses RAG for knowledge retrieval
    - Uses LangChain for document processing
    - Uses LangGraph for intelligent workflow
    - Uses Groq for code generation
    """
    
    def __init__(self):
        # Initialize Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment")
        
        self.groq_client = Groq(api_key=api_key)
        self.model_name = "llama-3.3-70b-versatile"
        
        # Initialize RAG engine
        print("🔧 Initializing RAG Engine...")
        self.rag = ArduinoRAG()
        
        # Load vector database
        if not self.rag.load_vector_store():
            print("⚠️ Vector database not found. Building new one...")
            documents = self.rag.load_documents()
            self.rag.create_vector_store(documents)
            self.rag.save_vector_store()
        
        # Initialize LangGraph workflow
        print("🔀 Initializing LangGraph Workflow...")
        self.workflow = ArduinoWorkflow()
        
        print("✅ Arduino Code Generator Ready!\n")
    
    def generate_code(self, user_query: str, board_type: str = "Arduino UNO") -> dict:
        """
        Generate Arduino code using complete RAG + LangGraph pipeline
        
        Process:
        1. LangGraph analyzes query complexity
        2. Routes to appropriate datasets
        3. RAG retrieves relevant Arduino knowledge
        4. Gemini generates code using retrieved context
        """
        
        print("\n" + "=" * 70)
        print("🤖 ARDUINO CODE GENERATION PIPELINE")
        print("=" * 70)
        print(f"📝 Query: {user_query}")
        print(f"🎯 Board: {board_type}")
        print("=" * 70)
        
        # Step 1: LangGraph Workflow Analysis
        print("\n🔀 Step 1: LangGraph Workflow Analysis")
        workflow_result = self.workflow.process(user_query, board_type)
        
        complexity = workflow_result["complexity"]
        dataset_filter = workflow_result["dataset_filter"]
        
        # Step 2: RAG Knowledge Retrieval
        print("\n📚 Step 2: RAG Knowledge Retrieval")
        print(f"   Searching for: {user_query}")
        
        # Retrieve relevant documents based on complexity
        k = 6 if complexity == "complex" else 4
        context = self.rag.get_context(user_query, k=k)
        
        print(f"   ✅ Retrieved {k} relevant documents")
        print(f"   📊 Context length: {len(context)} characters")
        
        # Step 3: Construct Enhanced Prompt
        print("\n✍️ Step 3: Constructing Enhanced Prompt")
        prompt = self._build_prompt(user_query, board_type, context, complexity)
        
        # Step 4: Groq Code Generation
        print("\n🧠 Step 4: Groq AI Code Generation")
        print("   Generating code...")
        
        try:
            chat_completion = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model_name,
                temperature=0.7,
                max_tokens=2048,
            )
            
            generated_code = chat_completion.choices[0].message.content
            
            # Clean up code
            generated_code = self._clean_code(generated_code)
            
            print("   ✅ Code generated successfully!")
            
            # Step 5: Validation
            print("\n✅ Step 5: Code Validation")
            validation = self._validate_code(generated_code)
            
            print("=" * 70)
            print("🎉 CODE GENERATION COMPLETE!")
            print("=" * 70 + "\n")
            
            return {
                "code": generated_code,
                "board": board_type,
                "complexity": complexity,
                "datasets_used": dataset_filter,
                "validation": validation,
                "context_length": len(context)
            }
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            raise Exception(f"Code generation failed: {str(e)}")
    
    def _build_prompt(self, query: str, board: str, context: str, complexity: str) -> str:
        """Build enhanced prompt with RAG context"""
        
        prompt = f"""You are an expert Arduino developer. Generate complete, production-ready Arduino code.

IMPORTANT: Use ONLY the following official Arduino reference data and examples:

{context}

TARGET BOARD: {board}
PROJECT COMPLEXITY: {complexity}
USER REQUEST: {query}

REQUIREMENTS:
1. Generate complete Arduino code with:
   - All necessary #include statements
   - Pin definitions with clear comments
   - Global variables
   - setup() function with proper initialization
   - loop() function with main logic
   - Helper functions if needed
   - Detailed comments explaining the code

2. Code Quality:
   - Use correct Arduino syntax from the reference data
   - Follow best practices from the examples
   - Include proper error handling
   - Use appropriate pin numbers for the board
   - Add serial debugging where useful

3. Hardware Awareness:
   - Use correct voltage levels for the board
   - Respect pin capabilities (PWM, analog, etc.)
   - Include proper wiring comments

4. Output Format:
   - Provide ONLY the Arduino code
   - No explanations before or after the code
   - Code should be ready to compile and upload

Generate the Arduino code now:
"""
        return prompt
    
    def _clean_code(self, code: str) -> str:
        """Clean up generated code"""
        # Remove markdown code blocks
        if "```" in code:
            parts = code.split("```")
            for part in parts:
                if part.strip().startswith(("cpp", "c", "arduino")):
                    code = "\n".join(part.split("\n")[1:])
                elif "void setup()" in part or "void loop()" in part:
                    code = part
        
        return code.strip()
    
    def _validate_code(self, code: str) -> dict:
        """Validate generated code"""
        validation = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Check for required functions
        if "void setup()" not in code and "void setup ()" not in code:
            validation["errors"].append("Missing setup() function")
            validation["valid"] = False
        
        if "void loop()" not in code and "void loop ()" not in code:
            validation["errors"].append("Missing loop() function")
            validation["valid"] = False
        
        # Check for common issues
        if "Serial.begin" in code and "Serial.print" not in code:
            validation["warnings"].append("Serial initialized but not used")
        
        if "pinMode" not in code and ("digitalWrite" in code or "digitalRead" in code):
            validation["warnings"].append("Digital I/O used without pinMode")
        
        # Print validation results
        if validation["valid"]:
            print("   ✅ Code structure is valid")
        else:
            print("   ⚠️ Code has structural issues:")
            for error in validation["errors"]:
                print(f"      - {error}")
        
        if validation["warnings"]:
            print("   ⚠️ Warnings:")
            for warning in validation["warnings"]:
                print(f"      - {warning}")
        
        return validation
    
    def explain_code(self, code: str) -> str:
        """Generate explanation for the code"""
        prompt = f"""Explain the following Arduino code in simple terms:

{code}

Provide:
1. Overview of what the code does
2. Hardware components used
3. Key functions and their purpose
4. How the code works step-by-step

Explanation:
"""
        chat_completion = self.groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=self.model_name,
            temperature=0.7,
            max_tokens=1024,
        )
        return chat_completion.choices[0].message.content


# Test the generator
if __name__ == "__main__":
    print("🚀 Testing Arduino Code Generator\n")
    
    generator = ArduinoCodeGenerator()
    
    # Test query
    test_query = "Create a temperature monitoring system using DHT22 sensor with LCD display"
    
    result = generator.generate_code(test_query, "Arduino UNO")
    
    print("\n📄 GENERATED CODE:")
    print("=" * 70)
    print(result["code"])
    print("=" * 70)
    
    print(f"\n📊 Metadata:")
    print(f"   Board: {result['board']}")
    print(f"   Complexity: {result['complexity']}")
    print(f"   Datasets: {result['datasets_used']}")
    print(f"   Context Length: {result['context_length']} chars")
