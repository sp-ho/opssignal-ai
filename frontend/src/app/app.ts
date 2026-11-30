import { Component, inject, ChangeDetectorRef } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { marked } from 'marked';
import {
  TelecomApi,
  TelecomMetrics,
  IncidentAnalysisResponse
} from './services/telecom-api';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, DecimalPipe],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  private readonly telecomApi = inject(TelecomApi);
  private readonly cdr = inject(ChangeDetectorRef);

  readonly dashboardTitle = 'Network Operations';

  analysisHtml = '';

  metrics: TelecomMetrics = {
    traffic_mbps: 450,
    latency_ms: 25,
    packet_loss_pct: 4.1,
    cpu_utilization_pct: 35,
    active_connections: 1100
  };

  result: IncidentAnalysisResponse | null = null;
  loading = false;
  errorMessage = '';

  
  analyzeIncident(): void {
    this.loading = true;
    this.errorMessage = '';
    this.result = null;

    this.telecomApi.analyzeIncident(this.metrics).subscribe({
      next: (response) => {
        console.log('API response received:', response);

        this.result = response;

        try {
          this.analysisHtml = marked.parse(
            response.incident_analysis,
            { async: false }
          ) as string;

          console.log('Generated HTML:', this.analysisHtml);

        } catch (error) {
          console.error('Markdown parsing failed:', error);
          this.errorMessage = 'Unable to format the AI analysis.';
        }

        this.loading = false;

        // Explicitly notify Angular to refresh the UI
        this.cdr.markForCheck();
      },
      error: (error) => {
        console.error('Incident analysis failed:', error);

        this.errorMessage =
          error.error?.detail || 'Unable to analyze the incident. Please try again.';

        this.loading = false;

        this.cdr.markForCheck();
      }
    });
  }
}
