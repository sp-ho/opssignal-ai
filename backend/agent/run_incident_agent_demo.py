from backend.agent.incident_agent import incident_agent


sample_state = {
    "metrics": {
        "traffic_mbps": 450.0,
        "latency_ms": 25.0,
        "packet_loss_pct": 4.1,
        "cpu_utilization_pct": 35.0,
        "active_connections": 1100,
    },
    "anomaly_detected": True,
    "incident_analysis": "",
}

result = incident_agent.invoke(sample_state)

print("\n===== OPSIGNAL AI INCIDENT ANALYSIS =====\n")
print(result["incident_analysis"])