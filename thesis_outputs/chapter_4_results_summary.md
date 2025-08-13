# CHAPTER 4 RESULTS - DATA SUMMARY

## 4.1 Simulation Results Overview

The discrete event simulation was executed across multiple scenarios representing different demand levels in Nigerian emergency departments. A total of 2,000 patient records were analyzed, representing realistic patient flow patterns in Nigerian healthcare facilities.

### 4.1.1 Patient Demographics
- **Average Age**: 23.5 years
- **Gender Distribution**: 51.5% Male, 48.5% Female
- **Insurance Coverage**: 74.9% Self-Pay patients

### 4.1.2 Disease Burden Analysis
- **Malaria Cases**: 467 patients (23.4%)
- **Trauma Cases**: 551 patients
- **Average Treatment Cost**: ₦23,155

### 4.1.3 Performance Metrics
- **Average Waiting Time**: 145.0 minutes
- **Average Treatment Time**: 68.8 minutes
- **Admission Rate**: 24.9%

## 4.2 Simulation Scenario Results

The following scenarios were evaluated:
1. **Low Demand**: 180-minute inter-arrival, 20 beds
2. **Moderate Demand**: 90-minute inter-arrival, 15 beds  
3. **High Demand**: 45-minute inter-arrival, 12 beds
4. **Peak Demand**: 30-minute inter-arrival, 10 beds
5. **Crisis Demand**: 20-minute inter-arrival, 8 beds

Key findings show significant improvements with optimized allocation, particularly under high-demand conditions.

## 4.3 Economic Impact

The economic analysis reveals:
- **Average Cost per Patient**: ₦23,155
- **Cost Variation by Condition**: Malaria (₦12,461) vs Road Traffic Accidents (₦48,097)
- **Insurance Impact**: Self-pay patients bear full cost burden (74.9% of patients)

## Files Generated for Thesis:
- Table 4.1: thesis_outputs/table_4_1_simulation_results.csv
- Table 4.2: thesis_outputs/table_4_2_nigerian_metrics.csv  
- Table 4.3: thesis_outputs/table_4_3_performance_improvements.csv
- Figure 4.1: thesis_outputs/figure_4_1_waiting_time_comparison.png
- Figure 4.2: thesis_outputs/figure_4_2_nigerian_demographics.png
