"""
LangGraph Workflow for Arduino Code Generation
Implements intelligent routing and decision making
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
import re


class WorkflowState(TypedDict):
    """State for the workflow"""
    query: str
    board_type: str
    complexity: str
    dataset_filter: str
    context: str
    code: str
    error: str


class ArduinoWorkflow:
    """LangGraph workflow for Arduino code generation"""
    
    def __init__(self):
        self.workflow = self._build_workflow()
    
    def analyze_complexity(self, state: WorkflowState) -> WorkflowState:
        """Analyze query complexity"""
        query = state["query"].lower()
        
        # Check for complex keywords
        complex_keywords = [
            "wifi", "bluetooth", "web server", "mqtt", "iot",
            "multiple sensors", "database", "api", "network",
            "esp32", "esp8266", "communication"
        ]
        
        # Check for simple keywords
        simple_keywords = [
            "blink", "led", "button", "basic", "simple",
            "single", "one"
        ]
        
        # Determine complexity
        if any(keyword in query for keyword in complex_keywords):
            state["complexity"] = "complex"
        elif any(keyword in query for keyword in simple_keywords):
            state["complexity"] = "simple"
        else:
            state["complexity"] = "medium"
        
        print(f"🔍 Complexity Analysis: {state['complexity']}")
        return state
    
    def route_dataset(self, state: WorkflowState) -> WorkflowState:
        """Route to appropriate dataset based on query"""
        query = state["query"].lower()
        filters = []
        
        # Determine which datasets to prioritize
        if any(word in query for word in ["sensor", "temperature", "humidity", "distance", "light", "moisture"]):
            filters.append("sensors")
        
        if any(word in query for word in ["motor", "servo", "relay", "buzzer", "actuator"]):
            filters.append("actuators")
        
        if any(word in query for word in ["wifi", "bluetooth", "serial", "i2c", "spi", "communication"]):
            filters.append("communication")
        
        if any(word in query for word in ["lcd", "oled", "display", "7-segment"]):
            filters.append("displays")
        
        if any(word in query for word in ["project", "system", "automation", "complete"]):
            filters.append("projects")
        
        if any(word in query for word in ["esp32", "esp8266", "uno", "nano", "mega", "board"]):
            filters.append("boards")
        
        # Default to basics if no specific category
        if not filters:
            filters.append("basics")
        
        state["dataset_filter"] = ", ".join(filters)
        print(f"📂 Dataset Routing: {state['dataset_filter']}")
        return state
    
    def validate_requirements(self, state: WorkflowState) -> WorkflowState:
        """Validate if query has all necessary information"""
        query = state["query"]
        
        # Check for board type
        if not state.get("board_type"):
            state["board_type"] = "Arduino UNO"  # Default
        
        # Check if query is too vague
        if len(query.split()) < 3:
            state["error"] = "Query too vague. Please provide more details."
        
        print(f"✅ Validation: Board={state['board_type']}")
        return state
    
    def should_retry(self, state: WorkflowState) -> Literal["retry", "proceed"]:
        """Decide if we should retry with different parameters"""
        if state.get("error"):
            return "retry"
        return "proceed"
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(WorkflowState)
        
        # Add nodes
        workflow.add_node("analyze", self.analyze_complexity)
        workflow.add_node("route", self.route_dataset)
        workflow.add_node("validate", self.validate_requirements)
        
        # Set entry point
        workflow.set_entry_point("analyze")
        
        # Add edges
        workflow.add_edge("analyze", "route")
        workflow.add_edge("route", "validate")
        workflow.add_conditional_edges(
            "validate",
            self.should_retry,
            {
                "retry": "analyze",
                "proceed": END
            }
        )
        
        return workflow.compile()
    
    def process(self, query: str, board_type: str = "Arduino UNO") -> WorkflowState:
        """Process a query through the workflow"""
        initial_state: WorkflowState = {
            "query": query,
            "board_type": board_type,
            "complexity": "",
            "dataset_filter": "",
            "context": "",
            "code": "",
            "error": ""
        }
        
        print("\n" + "=" * 60)
        print("🔀 LangGraph Workflow Processing")
        print("=" * 60)
        
        result = self.workflow.invoke(initial_state)
        
        print("=" * 60)
        print("✅ Workflow Complete")
        print("=" * 60 + "\n")
        
        return result


# Example usage
if __name__ == "__main__":
    workflow = ArduinoWorkflow()
    
    # Test queries
    test_queries = [
        "Create a simple LED blink program",
        "Build an ESP32 WiFi weather station with DHT22 sensor",
        "Make a servo motor control system"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        result = workflow.process(query, "Arduino UNO")
        print(f"   Complexity: {result['complexity']}")
        print(f"   Datasets: {result['dataset_filter']}")
