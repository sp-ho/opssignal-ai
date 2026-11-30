
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface TelecomMetrics {
  traffic_mbps: number;
  latency_ms: number;
  packet_loss_pct: number;
  cpu_utilization_pct: number;
  active_connections: number;
}

export interface IncidentAnalysisResponse {
  predicted_anomaly: number;
  status: string;
  incident_analysis: string;
}

@Injectable({
  providedIn: 'root'
})
export class TelecomApi {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = 'http://localhost:8000/api/v1';

  analyzeIncident(
    metrics: TelecomMetrics
  ): Observable<IncidentAnalysisResponse> {
    return this.http.post<IncidentAnalysisResponse>(
      `${this.apiUrl}/analyze-incident`,
      metrics
    );
  }
}
