"""LangGraph StateGraph pipeline for claims adjudication."""
import logging
from langgraph.graph import StateGraph
from app.agents.state import ClaimsState
from app.agents.nodes.intake import intake_node
from app.agents.nodes.policy_verification import policy_verification_node
from app.agents.nodes.damage_assessment import damage_assessment_node
from app.agents.nodes.fraud_detection import fraud_detection_node
from app.agents.nodes.adjudication import adjudication_node
from app.agents.nodes.communication import communication_node

logger = logging.getLogger(__name__)


def create_pipeline():
    """Create and compile the LangGraph StateGraph pipeline."""
    
    logger.info("Creating LangGraph pipeline...")
    
    # Create StateGraph
    graph = StateGraph(ClaimsState)
    
    # Add all nodes
    graph.add_node("intake", intake_node)
    graph.add_node("policy_verification", policy_verification_node)
    graph.add_node("damage_assessment", damage_assessment_node)
    graph.add_node("fraud_detection", fraud_detection_node)
    graph.add_node("adjudication", adjudication_node)
    graph.add_node("communication", communication_node)
    
    # Define sequential edges
    graph.add_edge("intake", "policy_verification")
    graph.add_edge("policy_verification", "damage_assessment")
    graph.add_edge("damage_assessment", "fraud_detection")
    graph.add_edge("fraud_detection", "adjudication")
    graph.add_edge("adjudication", "communication")
    
    # Set entry point
    graph.set_entry_point("intake")
    
    # Set end point
    graph.set_finish_point("communication")
    
    # Compile
    compiled_graph = graph.compile()
    logger.info("Pipeline created and compiled successfully")
    
    return compiled_graph


# Compile pipeline once at module load time
pipeline = create_pipeline()
