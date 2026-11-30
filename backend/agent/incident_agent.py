"""LangGraph agent for telecom incident analysis."""

from typing import TypedDict

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from backend.rag.vector_store import get_vector_store


# 1. Define the agent state.
class IncidentState(TypedDict):
    metrics: dict
    anomaly_detected: bool
    retrieved_knowledge: str
    incident_analysis: str

# 2. Define the knowledge retrieval node.
def retrieve_knowledge(state: IncidentState):
    """Retrieve relevant troubleshooting knowledge from ChromaDB."""

    metrics = state["metrics"]

    query = f"""
    Telecom network incident troubleshooting:
    Traffic: {metrics["traffic_mbps"]} Mbps
    Latency: {metrics["latency_ms"]} ms
    Packet loss: {metrics["packet_loss_pct"]}%
    CPU utilization: {metrics["cpu_utilization_pct"]}%
    Active connections: {metrics["active_connections"]}
    """

    vector_store = get_vector_store()

    results = vector_store.similarity_search(query, k=3)

    print("\nRetrieved knowledge sources:")
    for document in results:
        print("-", document.metadata.get("source"))

    knowledge = "\n\n".join(
        f"Source: {document.metadata.get('source', 'Unknown')}\n"
        f"{document.page_content}"
        for document in results
    )

    return {
        "retrieved_knowledge": knowledge
    }

# 3. Initialize Gemini through Vertex AI.
llm = ChatGoogleGenerativeAI(
    model="gemini-4-hydrogen",
    project="opssignal-ai",
    temperature=0.2,
)


# 4. Define the incident analysis node.
def analyze_incident(state: IncidentState):

    metrics = state["metrics"]
    anomaly_detected = state["anomaly_detected"]
    retrieved_knowledge = state["retrieved_knowledge"]

    prompt = f"""
    You are a telecom network troubleshooting assistant.

    Analyze the following network metrics:

    Traffic: {metrics["traffic_mbps"]} Mbps
    Latency: {metrics["latency_ms"]} ms
    Packet loss: {metrics["packet_loss_pct"]}%
    CPU utilization: {metrics["cpu_utilization_pct"]}%
    Active connections: {metrics["active_connections"]}

    Anomaly detected by ML model: {anomaly_detected}

    Relevant troubleshooting knowledge retrieved from the knowledge base:

    {retrieved_knowledge}

    Use this knowledge as supporting reference material.
    Clearly distinguish documented troubleshooting guidance from hypotheses
    about this particular incident.
    Do not assume that a possible cause is confirmed.

    Provide:

    1. Incident summary
    2. Potential technical causes
    3. Potential customer impact
    4. Recommended troubleshooting steps

    Clearly distinguish observations from hypotheses.
    Do not claim a root cause without evidence.
    """

    response = llm.invoke(prompt)

    return {
        "incident_analysis": response.text
    }


# 5. Build the LangGraph workflow.
workflow = StateGraph(IncidentState)

# Register workflow nodes
workflow.add_node("retrieve_knowledge", retrieve_knowledge)
workflow.add_node("analyze_incident", analyze_incident)

# Define execution order
workflow.add_edge(START, "retrieve_knowledge")
workflow.add_edge("retrieve_knowledge", "analyze_incident")
workflow.add_edge("analyze_incident", END)

# Compile the workflow
incident_agent = workflow.compile()
