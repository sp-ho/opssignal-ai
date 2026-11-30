# High Network Latency

## Overview
High network latency occurs when packets take longer than expected to travel between network endpoints. It can negatively affect voice calls, video streaming, online applications, and other latency-sensitive services.

## Common Symptoms
- Increased round-trip time (RTT)
- Slow application response times
- Delayed voice or video communication
- Increased network response times during peak traffic

## Potential Causes
- Network congestion
- Routing inefficiencies or suboptimal paths
- High utilization of network interfaces
- overloaded network devices
- Packet retransmissions
- Server-side processing delays

## Investigation Steps
1. Compare current latency against historical baselines.
2. Check whether latency increases coincide with traffic spikes.
3. Examine packet loss and network interface statistics.
4. Compare latency across network paths and endpoints.
5. Check device CPU and memory utilization.
6. Determine whether the issue affects one endpoint or multiple customers.

## Recommended Actions
- Investigate congested network segments.
- Review routing paths and network device performance.
- Check interface errors and retransmission statistics.
- Compare current metrics with normal operating conditions.
- Escalate persistent latency issues to the network engineering team.

## Important Notes
High latency alone does not establish a root cause. Additional telemetry and network path information are required to confirm the underlying issue.