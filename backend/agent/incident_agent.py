"""LangGraph agent for telecom incident analysis."""

from typing import TypedDict

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END


# 1. Define the agent state.
class IncidentState(TypedDict):
    metrics: dict
    anomaly_detected: bool
    incident_analysis: str


# 2. Initialize Gemini through Vertex AI.
llm = ChatGoogleGenerativeAI(
    model="gemini-4-hydrogen",
    project="opssignal-ai",
    temperature=0.2,
)


# 3. Define the incident analysis node.
def analyze_incident(state: IncidentState):

    metrics = state["metrics"]
    anomaly_detected = state["anomaly_detected"]

    prompt = f"""
    You are a telecom network troubleshooting assistant.

    Analyze the following network metrics:

    Traffic: {metrics["traffic_mbps"]} Mbps
    Latency: {metrics["latency_ms"]} ms
    Packet loss: {metrics["packet_loss_pct"]}%
    CPU utilization: {metrics["cpu_utilization_pct"]}%
    Active connections: {metrics["active_connections"]}

    Anomaly detected by ML model: {anomaly_detected}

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


# 4. Build the LangGraph workflow.
workflow = StateGraph(IncidentState)

workflow.add_node("analyze_incident", analyze_incident)

workflow.add_edge(START, "analyze_incident")
workflow.add_edge("analyze_incident", END)


# 5. Compile the graph.
incident_agent = workflow.compile()
