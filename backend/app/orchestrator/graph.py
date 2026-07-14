from langgraph.graph import StateGraph, START, END
from backend.app.orchestrator.state import AgentState
from backend.app.orchestrator.nodes.CWD import cwd_node
from backend.app.orchestrator.nodes.planning import (
    requirements_analyst_node,
    product_manager_node,
    architect_node,
    business_analyst_node,
    ui_ux_designer_node
)
from backend.app.orchestrator.nodes.development import (
    database_engineer_node,
    backend_engineer_node,
    frontend_engineer_node
)
from backend.app.orchestrator.nodes.review import (
    security_reviewer_node,
    qa_engineer_node
)
from backend.app.orchestrator.nodes.devops import devops_node
from backend.app.orchestrator.nodes.client_approval import client_approval_node

def route_from_cwd(state: AgentState):
    """
    Conditional routing function from CWD. Fans out parallel execution branches 
    or handles single steps based on the current stage of the state machine.
    """
    stage = state.get("current_stage")
    status = state.get("status")
    
    if stage == "PLANNING":
        return ["requirements_analyst", "product_manager", "architect", "business_analyst", "ui_ux_designer"]
    elif stage == "DEVELOPING":
        return ["database_engineer", "backend_engineer", "frontend_engineer"]
    elif stage == "SECURITY_REVIEW":
        return ["security_reviewer"]
    elif stage == "QA_TESTING":
        return ["qa_engineer"]
    elif stage == "WAITING_FOR_CLIENT":
        return "client_approval"
    elif stage == "DEPLOYING":
        return "devops"
    elif stage == "COMPLETE" or status == "FAILED":
        return "end"
    else:
        return "end"

def create_graph() -> StateGraph:
    # Initialize the state graph with our software development team state schema
    builder = StateGraph(AgentState)
    
    # 1. Register all nodes
    builder.add_node("CWD", cwd_node)
    
    # Planning Nodes
    builder.add_node("requirements_analyst", requirements_analyst_node)
    builder.add_node("product_manager", product_manager_node)
    builder.add_node("architect", architect_node)
    builder.add_node("business_analyst", business_analyst_node)
    builder.add_node("ui_ux_designer", ui_ux_designer_node)
    
    # Development Nodes
    builder.add_node("database_engineer", database_engineer_node)
    builder.add_node("backend_engineer", backend_engineer_node)
    builder.add_node("frontend_engineer", frontend_engineer_node)
    
    # Review Nodes
    builder.add_node("security_reviewer", security_reviewer_node)
    builder.add_node("qa_engineer", qa_engineer_node)
    
    # Deployment & Gate Nodes
    builder.add_node("devops", devops_node)
    builder.add_node("client_approval", client_approval_node)
    
    # 2. Define edges and routing
    # START starts at CWD node
    builder.add_edge(START, "CWD")
    
    # Register parallel planning forks and joins
    builder.add_edge("requirements_analyst", "CWD")
    builder.add_edge("product_manager", "CWD")
    builder.add_edge("architect", "CWD")
    builder.add_edge("business_analyst", "CWD")
    builder.add_edge("ui_ux_designer", "CWD")
    
    # Register parallel development forks and joins
    builder.add_edge("database_engineer", "CWD")
    builder.add_edge("backend_engineer", "CWD")
    builder.add_edge("frontend_engineer", "CWD")
    
    # Register parallel review forks and joins
    builder.add_edge("security_reviewer", "CWD")
    builder.add_edge("qa_engineer", "CWD")
    
    # DevOps and Client approval route back to CWD
    builder.add_edge("devops", "CWD")
    builder.add_edge("client_approval", "CWD")
    
    # Define CWD conditional routing decisions
    builder.add_conditional_edges(
        "CWD",
        route_from_cwd,
        {
            "requirements_analyst": "requirements_analyst",
            "product_manager": "product_manager",
            "architect": "architect",
            "business_analyst": "business_analyst",
            "ui_ux_designer": "ui_ux_designer",
            "database_engineer": "database_engineer",
            "backend_engineer": "backend_engineer",
            "frontend_engineer": "frontend_engineer",
            "security_reviewer": "security_reviewer",
            "qa_engineer": "qa_engineer",
            "client_approval": "client_approval",
            "devops": "devops",
            "end": END
        }
    )
    
    return builder

def compile_graph(checkpointer=None):
    """
    Compiles the website developer workflow graph.
    Configures a hard-stop interrupt before client approval node.
    """
    builder = create_graph()
    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["client_approval"]
    )
