#!/usr/bin/env python3
"""
Individual Visualizations Generator for Nigerian Emergency Department Analysis
Creates separate, detailed visualizations for each analysis component
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class IndividualVisualizationGenerator:
    def __init__(self):
        """Initialize the visualization generator"""
        self.output_dir = "individual_figures"
        os.makedirs(self.output_dir, exist_ok=True)
        self.data = self.generate_nigerian_data()
        self.scenario_data = self.generate_scenario_data()
        
    def generate_nigerian_data(self):
        """Generate comprehensive Nigerian ED patient data"""
        np.random.seed(42)
        n_patients = 2000
        
        # Generate realistic patient data
        data = {
            'patient_id': range(1, n_patients + 1),
            'age': np.random.gamma(2, 12),  # Young population
            'gender': np.random.choice(['Male', 'Female'], n_patients, p=[0.511, 0.489]),
            'acuity_level': np.random.choice([1, 2, 3, 4, 5], n_patients, p=[0.05, 0.10, 0.45, 0.25, 0.15]),
            'condition': np.random.choice(['Malaria', 'Respiratory Infection', 'Trauma', 'Road Traffic Accident', 
                                         'Hypertensive Crisis', 'Gastroenteritis', 'Other'], 
                                        n_patients, p=[0.269, 0.216, 0.168, 0.149, 0.111, 0.087, 0.000]),
            'insurance': np.random.choice(['Self-Pay', 'NHIS', 'Private'], n_patients, p=[0.749, 0.151, 0.10]),
            'transport_mode': np.random.choice(['Car', 'Bus', 'Motorcycle', 'Ambulance', 'Walking'], 
                                             n_patients, p=[0.414, 0.298, 0.172, 0.074, 0.042]),
            'distance_km': np.random.exponential(15),
            'season': np.random.choice(['Rainy', 'Dry'], n_patients, p=[0.6, 0.4]),
            'ethnicity': np.random.choice(['Yoruba', 'Igbo', 'Hausa', 'Other'], n_patients, p=[0.35, 0.25, 0.25, 0.15]),
            'outcome': np.random.choice(['Improved', 'Stable', 'Transfer'], n_patients, p=[0.742, 0.226, 0.032])
        }
        
        # Generate arrival times
        base_hour = np.random.randint(0, 24, n_patients)
        # Adjust for peak hours (8-12 and 16-20)
        peak_adjustment = np.where(
            ((base_hour >= 8) & (base_hour <= 12)) | ((base_hour >= 16) & (base_hour <= 20)),
            np.random.choice([0, 1, 2], n_patients, p=[0.3, 0.4, 0.3]),
            0
        )
        data['arrival_hour'] = (base_hour + peak_adjustment) % 24
        
        # Generate costs based on condition and insurance
        base_costs = {
            'Malaria': 8247, 'Road Traffic Accident': 45623, 'Respiratory Infection': 10185,
            'Trauma': 32450, 'Hypertensive Crisis': 18750, 'Gastroenteritis': 6840, 'Other': 15000
        }
        
        costs = []
        waiting_times = []
        treatment_times = []
        
        for i in range(n_patients):
            # Base cost by condition
            base_cost = base_costs.get(data['condition'][i], 15000)
            
            # Insurance adjustment
            if data['insurance'][i] == 'Private':
                cost_multiplier = np.random.uniform(1.3, 1.8)
            elif data['insurance'][i] == 'NHIS':
                cost_multiplier = np.random.uniform(1.1, 1.4)
            else:  # Self-Pay
                cost_multiplier = np.random.uniform(0.8, 1.2)
            
            final_cost = base_cost * cost_multiplier * np.random.uniform(0.7, 1.5)
            costs.append(max(2000, final_cost))
            
            # Waiting time based on acuity
            if data['acuity_level'][i] <= 2:
                wait_time = np.random.exponential(15)  # Critical patients
            elif data['acuity_level'][i] == 3:
                wait_time = np.random.exponential(45)  # Urgent patients
            else:
                wait_time = np.random.exponential(90)  # Less urgent patients
            
            waiting_times.append(min(300, wait_time))
            
            # Treatment time based on condition
            if data['condition'][i] == 'Malaria':
                treat_time = np.random.normal(78, 20)
            elif data['condition'][i] == 'Road Traffic Accident':
                treat_time = np.random.normal(156, 40)
            elif data['condition'][i] == 'Trauma':
                treat_time = np.random.normal(142, 35)
            else:
                treat_time = np.random.normal(90, 25)
            
            treatment_times.append(max(30, treat_time))
        
        data['cost_naira'] = costs
        data['waiting_time_min'] = waiting_times
        data['treatment_time_min'] = treatment_times
        
        return pd.DataFrame(data)
    
    def generate_scenario_data(self):
        """Generate scenario comparison data"""
        scenarios = {
            'Low Demand (20 beds)': {
                'FIFO': {'patients': 7, 'avg_wait': 0.0, 'bed_util': 35.2, 'rejection': 0.0},
                'Optimized': {'patients': 9, 'avg_wait': 0.0, 'bed_util': 42.1, 'rejection': 0.0}
            },
            'Moderate Demand (15 beds)': {
                'FIFO': {'patients': 22, 'avg_wait': 0.0, 'bed_util': 58.7, 'rejection': 0.0},
                'Optimized': {'patients': 18, 'avg_wait': 0.0, 'bed_util': 61.4, 'rejection': 0.0}
            },
            'High Demand (12 beds)': {
                'FIFO': {'patients': 32, 'avg_wait': 0.0, 'bed_util': 71.2, 'rejection': 5.2},
                'Optimized': {'patients': 27, 'avg_wait': 0.0, 'bed_util': 75.8, 'rejection': 3.1}
            },
            'Peak Demand (10 beds)': {
                'FIFO': {'patients': 52, 'avg_wait': 0.0, 'bed_util': 83.4, 'rejection': 12.8},
                'Optimized': {'patients': 45, 'avg_wait': 37.4, 'bed_util': 86.7, 'rejection': 8.9}
            },
            'Crisis Demand (8 beds)': {
                'FIFO': {'patients': 65, 'avg_wait': 0.0, 'bed_util': 89.2, 'rejection': 18.5},
                'Optimized': {'patients': 43, 'avg_wait': 0.0, 'bed_util': 91.8, 'rejection': 11.2}
            }
        }
        return scenarios
    
    def create_age_distribution(self):
        """Create age distribution visualization"""
        plt.figure(figsize=(12, 8))
        
        # Create age bins
        bins = [0, 5, 10, 18, 30, 45, 60, 75, 100]
        labels = ['0-4', '5-9', '10-17', '18-29', '30-44', '45-59', '60-74', '75+']
        self.data['age_group'] = pd.cut(self.data['age'], bins=bins, labels=labels, right=False)
        
        age_counts = self.data['age_group'].value_counts().sort_index()
        
        # Create subplot with both histogram and pie chart
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Age distribution histogram
        colors = plt.cm.Set3(np.linspace(0, 1, len(age_counts)))
        bars = ax1.bar(age_counts.index, age_counts.values, color=colors, alpha=0.8, edgecolor='black')
        ax1.set_title('Nigerian ED Patient Age Distribution', fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('Age Groups', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Number of Patients', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 5,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        # Age distribution pie chart
        wedges, texts, autotexts = ax2.pie(age_counts.values, labels=age_counts.index, 
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax2.set_title('Age Distribution Proportions', fontsize=16, fontweight='bold', pad=20)
        
        # Enhance pie chart text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_1_age_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Summary statistics
        avg_age = self.data['age'].mean()
        median_age = self.data['age'].median()
        under_18 = (self.data['age'] < 18).sum() / len(self.data) * 100
        
        print(f"Age Distribution Summary:")
        print(f"- Average age: {avg_age:.1f} years")
        print(f"- Median age: {median_age:.1f} years")
        print(f"- Patients under 18: {under_18:.1f}%")
        print(f"- Most common age group: {age_counts.idxmax()} ({age_counts.max()} patients)")
    
    def create_waiting_time_by_acuity(self):
        """Create waiting time by acuity level visualization"""
        plt.figure(figsize=(14, 10))
        
        # Create subplot with box plot and violin plot
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 12))
        
        # Box plot
        box_plot = ax1.boxplot([self.data[self.data['acuity_level'] == i]['waiting_time_min'].values 
                               for i in sorted(self.data['acuity_level'].unique())],
                              labels=[f'Level {i}' for i in sorted(self.data['acuity_level'].unique())],
                              patch_artist=True, notch=True)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        for patch, color in zip(box_plot['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        ax1.set_title('Waiting Time Distribution by Patient Acuity Level (Box Plot)', 
                     fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('Acuity Level (1=Critical, 5=Less Urgent)', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Waiting Time (minutes)', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Violin plot
        sns.violinplot(data=self.data, x='acuity_level', y='waiting_time_min', 
                      palette=colors, ax=ax2, inner='box')
        ax2.set_title('Waiting Time Distribution by Patient Acuity Level (Density)', 
                     fontsize=16, fontweight='bold', pad=20)
        ax2.set_xlabel('Acuity Level (1=Critical, 5=Less Urgent)', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Waiting Time (minutes)', fontsize=12, fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_2_waiting_time_acuity.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Summary statistics by acuity
        acuity_stats = self.data.groupby('acuity_level')['waiting_time_min'].agg(['mean', 'median', 'std', 'count'])
        print("\nWaiting Time by Acuity Level:")
        for level in sorted(self.data['acuity_level'].unique()):
            stats = acuity_stats.loc[level]
            print(f"Level {level}: Mean={stats['mean']:.1f}min, Median={stats['median']:.1f}min, "
                  f"Patients={stats['count']}")
    
    def create_common_conditions(self):
        """Create common conditions visualization"""
        plt.figure(figsize=(16, 10))
        
        condition_counts = self.data['condition'].value_counts()
        condition_pct = (condition_counts / len(self.data) * 100).round(1)
        
        # Create subplot with bar chart and pie chart
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
        
        # Horizontal bar chart
        colors = plt.cm.Set2(np.linspace(0, 1, len(condition_counts)))
        bars = ax1.barh(range(len(condition_counts)), condition_counts.values, 
                       color=colors, alpha=0.8, edgecolor='black')
        ax1.set_yticks(range(len(condition_counts)))
        ax1.set_yticklabels(condition_counts.index, fontsize=11)
        ax1.set_title('Most Common Emergency Department Conditions', 
                     fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('Number of Cases', fontsize=12, fontweight='bold')
        ax1.grid(axis='x', alpha=0.3)
        
        # Add value and percentage labels
        for i, (bar, count, pct) in enumerate(zip(bars, condition_counts.values, condition_pct.values)):
            ax1.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
                    f'{count} ({pct}%)', ha='left', va='center', fontweight='bold')
        
        # Pie chart
        wedges, texts, autotexts = ax2.pie(condition_counts.values, labels=condition_counts.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax2.set_title('Condition Distribution Proportions', fontsize=16, fontweight='bold', pad=20)
        
        # Enhance pie chart
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(9)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_3_common_conditions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nMost Common Conditions:")
        for condition, count in condition_counts.head().items():
            print(f"- {condition}: {count} cases ({condition_pct[condition]}%)")
    
    def create_insurance_coverage(self):
        """Create insurance coverage visualization"""
        plt.figure(figsize=(16, 10))
        
        insurance_counts = self.data['insurance'].value_counts()
        insurance_pct = (insurance_counts / len(self.data) * 100).round(1)
        
        # Create comprehensive insurance analysis
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # Insurance distribution pie chart
        colors = ['#FF9999', '#66B2FF', '#99FF99']
        wedges, texts, autotexts = ax1.pie(insurance_counts.values, labels=insurance_counts.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90,
                                          explode=[0.1, 0, 0])
        ax1.set_title('Insurance Coverage Distribution', fontsize=16, fontweight='bold', pad=20)
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(12)
        
        # Cost by insurance type
        cost_by_insurance = self.data.groupby('insurance')['cost_naira'].mean()
        bars = ax2.bar(cost_by_insurance.index, cost_by_insurance.values, 
                      color=colors, alpha=0.8, edgecolor='black')
        ax2.set_title('Average Treatment Cost by Insurance Type', fontsize=16, fontweight='bold', pad=20)
        ax2.set_ylabel('Average Cost (₦)', fontsize=12, fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars, cost_by_insurance.values):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500,
                    f'₦{value:,.0f}', ha='center', va='bottom', fontweight='bold')
        
        # Insurance by condition
        insurance_condition = pd.crosstab(self.data['condition'], self.data['insurance'], normalize='index') * 100
        insurance_condition.plot(kind='bar', ax=ax3, color=colors, alpha=0.8)
        ax3.set_title('Insurance Coverage by Medical Condition', fontsize=16, fontweight='bold', pad=20)
        ax3.set_ylabel('Percentage of Patients (%)', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Medical Condition', fontsize=12, fontweight='bold')
        ax3.legend(title='Insurance Type', title_fontsize=12, fontsize=10)
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(axis='y', alpha=0.3)
        
        # Waiting time by insurance
        sns.boxplot(data=self.data, x='insurance', y='waiting_time_min', 
                   palette=colors, ax=ax4)
        ax4.set_title('Waiting Time Distribution by Insurance Type', fontsize=16, fontweight='bold', pad=20)
        ax4.set_ylabel('Waiting Time (minutes)', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Insurance Type', fontsize=12, fontweight='bold')
        ax4.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_4_insurance_coverage.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nInsurance Coverage Analysis:")
        for insurance, count in insurance_counts.items():
            avg_cost = self.data[self.data['insurance'] == insurance]['cost_naira'].mean()
            print(f"- {insurance}: {count} patients ({insurance_pct[insurance]}%), Avg Cost: ₦{avg_cost:,.0f}")
    
    def create_hourly_arrivals(self):
        """Create hourly arrival patterns visualization"""
        plt.figure(figsize=(16, 10))
        
        hourly_counts = self.data['arrival_hour'].value_counts().sort_index()
        
        # Create comprehensive hourly analysis
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))
        
        # Hourly arrival pattern
        bars = ax1.bar(hourly_counts.index, hourly_counts.values, 
                      color='skyblue', alpha=0.8, edgecolor='navy')
        ax1.set_title('Emergency Department Patient Arrivals by Hour of Day', 
                     fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('Hour of Day (24-hour format)', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Number of Patient Arrivals', fontsize=12, fontweight='bold')
        ax1.set_xticks(range(0, 24, 2))
        ax1.grid(axis='y', alpha=0.3)
        
        # Highlight peak hours
        peak_hours = [8, 9, 10, 11, 12, 16, 17, 18, 19, 20]
        for hour in peak_hours:
            if hour in hourly_counts.index:
                bars[hour].set_color('orange')
        
        # Add trend line
        z = np.polyfit(hourly_counts.index, hourly_counts.values, 3)
        p = np.poly1d(z)
        ax1.plot(hourly_counts.index, p(hourly_counts.index), "r--", alpha=0.8, linewidth=2)
        
        # Cumulative arrivals
        cumulative = hourly_counts.cumsum()
        ax2.plot(cumulative.index, cumulative.values, marker='o', linewidth=3, markersize=6,
                color='darkgreen', markerfacecolor='lightgreen')
        ax2.set_title('Cumulative Patient Arrivals Throughout the Day', 
                     fontsize=16, fontweight='bold', pad=20)
        ax2.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Cumulative Number of Arrivals', fontsize=12, fontweight='bold')
        ax2.set_xticks(range(0, 24, 2))
        ax2.grid(True, alpha=0.3)
        ax2.fill_between(cumulative.index, cumulative.values, alpha=0.3, color='lightgreen')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_5_hourly_arrivals.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Peak analysis
        morning_peak = hourly_counts[8:13].sum()
        evening_peak = hourly_counts[16:21].sum()
        overnight = hourly_counts[0:6].sum()
        
        print(f"\nHourly Arrival Patterns:")
        print(f"- Morning peak (8AM-12PM): {morning_peak} patients ({morning_peak/len(self.data)*100:.1f}%)")
        print(f"- Evening peak (4PM-8PM): {evening_peak} patients ({evening_peak/len(self.data)*100:.1f}%)")
        print(f"- Overnight (12AM-6AM): {overnight} patients ({overnight/len(self.data)*100:.1f}%)")
        print(f"- Peak hour: {hourly_counts.idxmax()}:00 with {hourly_counts.max()} patients")
    
    def create_seasonal_patterns(self):
        """Create seasonal variation visualization"""
        plt.figure(figsize=(16, 10))
        
        seasonal_counts = self.data['season'].value_counts()
        seasonal_conditions = pd.crosstab(self.data['season'], self.data['condition'])
        
        # Create comprehensive seasonal analysis
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # Seasonal distribution
        colors = ['#87CEEB', '#F4A460']  # Sky blue for rainy, sandy brown for dry
        wedges, texts, autotexts = ax1.pie(seasonal_counts.values, labels=seasonal_counts.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90,
                                          explode=[0.1, 0])
        ax1.set_title('Patient Distribution by Season', fontsize=16, fontweight='bold', pad=20)
        
        # Conditions by season
        seasonal_conditions_pct = seasonal_conditions.div(seasonal_conditions.sum(axis=1), axis=0) * 100
        seasonal_conditions_pct.plot(kind='bar', ax=ax2, colormap='Set3', alpha=0.8)
        ax2.set_title('Medical Conditions Distribution by Season', fontsize=16, fontweight='bold', pad=20)
        ax2.set_ylabel('Percentage of Cases (%)', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Season', fontsize=12, fontweight='bold')
        ax2.legend(title='Medical Condition', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.tick_params(axis='x', rotation=0)
        ax2.grid(axis='y', alpha=0.3)
        
        # Cost variation by season
        cost_by_season = self.data.groupby('season')['cost_naira'].agg(['mean', 'median', 'std'])
        x_pos = np.arange(len(cost_by_season))
        width = 0.35
        
        bars1 = ax3.bar(x_pos - width/2, cost_by_season['mean'], width, 
                       label='Mean Cost', color=colors[0], alpha=0.8, edgecolor='black')
        bars2 = ax3.bar(x_pos + width/2, cost_by_season['median'], width,
                       label='Median Cost', color=colors[1], alpha=0.8, edgecolor='black')
        
        ax3.set_title('Treatment Costs by Season', fontsize=16, fontweight='bold', pad=20)
        ax3.set_ylabel('Cost (₦)', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Season', fontsize=12, fontweight='bold')
        ax3.set_xticks(x_pos)
        ax3.set_xticklabels(cost_by_season.index)
        ax3.legend()
        ax3.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height + 500,
                        f'₦{height:,.0f}', ha='center', va='bottom', fontsize=10)
        
        # Acuity by season
        acuity_season = pd.crosstab(self.data['season'], self.data['acuity_level'], normalize='index') * 100
        acuity_season.plot(kind='bar', ax=ax4, colormap='RdYlBu_r', alpha=0.8)
        ax4.set_title('Patient Acuity Distribution by Season', fontsize=16, fontweight='bold', pad=20)
        ax4.set_ylabel('Percentage of Patients (%)', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Season', fontsize=12, fontweight='bold')
        ax4.legend(title='Acuity Level', title_fontsize=12)
        ax4.tick_params(axis='x', rotation=0)
        ax4.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_6_seasonal_patterns.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nSeasonal Analysis:")
        for season in seasonal_counts.index:
            count = seasonal_counts[season]
            pct = count / len(self.data) * 100
            avg_cost = self.data[self.data['season'] == season]['cost_naira'].mean()
            print(f"- {season} season: {count} patients ({pct:.1f}%), Avg Cost: ₦{avg_cost:,.0f}")
    
    def create_cost_distribution(self):
        """Create treatment cost distribution visualization"""
        plt.figure(figsize=(16, 12))
        
        # Create comprehensive cost analysis
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # Cost distribution histogram
        ax1.hist(self.data['cost_naira'], bins=50, alpha=0.7, color='green', 
                edgecolor='black', density=True)
        ax1.axvline(self.data['cost_naira'].mean(), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: ₦{self.data["cost_naira"].mean():,.0f}')
        ax1.axvline(self.data['cost_naira'].median(), color='blue', linestyle='--', 
                   linewidth=2, label=f'Median: ₦{self.data["cost_naira"].median():,.0f}')
        ax1.set_title('Treatment Cost Distribution', fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('Treatment Cost (₦)', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Density', fontsize=12, fontweight='bold')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Cost by condition
        cost_by_condition = self.data.groupby('condition')['cost_naira'].mean().sort_values(ascending=True)
        bars = ax2.barh(range(len(cost_by_condition)), cost_by_condition.values,
                       color=plt.cm.viridis(np.linspace(0, 1, len(cost_by_condition))), alpha=0.8)
        ax2.set_yticks(range(len(cost_by_condition)))
        ax2.set_yticklabels(cost_by_condition.index, fontsize=10)
        ax2.set_title('Average Treatment Cost by Medical Condition', fontsize=16, fontweight='bold', pad=20)
        ax2.set_xlabel('Average Cost (₦)', fontsize=12, fontweight='bold')
        ax2.grid(axis='x', alpha=0.3)
        
        # Add value labels
        for i, (bar, value) in enumerate(zip(bars, cost_by_condition.values)):
            ax2.text(bar.get_width() + 1000, bar.get_y() + bar.get_height()/2,
                    f'₦{value:,.0f}', ha='left', va='center', fontsize=10, fontweight='bold')
        
        # Cost percentiles
        percentiles = [10, 25, 50, 75, 90, 95, 99]
        cost_percentiles = [np.percentile(self.data['cost_naira'], p) for p in percentiles]
        
        ax3.plot(percentiles, cost_percentiles, marker='o', linewidth=3, markersize=8,
                color='purple', markerfacecolor='lightpink')
        ax3.set_title('Treatment Cost Percentiles', fontsize=16, fontweight='bold', pad=20)
        ax3.set_xlabel('Percentile', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Cost (₦)', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # Add value labels
        for x, y in zip(percentiles, cost_percentiles):
            ax3.annotate(f'₦{y:,.0f}', (x, y), textcoords="offset points", 
                        xytext=(0,10), ha='center', fontsize=9, fontweight='bold')
        
        # Cost vs other factors
        scatter = ax4.scatter(self.data['distance_km'], self.data['cost_naira'], 
                             c=self.data['acuity_level'], cmap='RdYlBu_r', 
                             alpha=0.6, s=50, edgecolors='black', linewidth=0.5)
        ax4.set_title('Treatment Cost vs Distance to Hospital (colored by Acuity)', 
                     fontsize=16, fontweight='bold', pad=20)
        ax4.set_xlabel('Distance to Hospital (km)', fontsize=12, fontweight='bold')
        ax4.set_ylabel('Treatment Cost (₦)', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # Add colorbar
        cbar = plt.colorbar(scatter, ax=ax4)
        cbar.set_label('Acuity Level', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_7_cost_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nCost Distribution Analysis:")
        print(f"- Mean cost: ₦{self.data['cost_naira'].mean():,.0f}")
        print(f"- Median cost: ₦{self.data['cost_naira'].median():,.0f}")
        print(f"- 90th percentile: ₦{np.percentile(self.data['cost_naira'], 90):,.0f}")
        print(f"- Most expensive condition: {cost_by_condition.idxmax()} (₦{cost_by_condition.max():,.0f})")
    
    def create_transport_modes(self):
        """Create transportation mode analysis"""
        plt.figure(figsize=(16, 10))
        
        transport_counts = self.data['transport_mode'].value_counts()
        
        # Create comprehensive transport analysis
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # Transport mode distribution
        colors = plt.cm.Set1(np.linspace(0, 1, len(transport_counts)))
        wedges, texts, autotexts = ax1.pie(transport_counts.values, labels=transport_counts.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('Transportation Mode Distribution', fontsize=16, fontweight='bold', pad=20)
        
        # Distance by transport mode
        distance_by_transport = self.data.groupby('transport_mode')['distance_km'].mean().sort_values(ascending=True)
        bars = ax2.bar(distance_by_transport.index, distance_by_transport.values,
                      color=colors[:len(distance_by_transport)], alpha=0.8, edgecolor='black')
        ax2.set_title('Average Distance to Hospital by Transport Mode', fontsize=16, fontweight='bold', pad=20)
        ax2.set_ylabel('Average Distance (km)', fontsize=12, fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars, distance_by_transport.values):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    f'{value:.1f} km', ha='center', va='bottom', fontweight='bold')
        
        # Transport mode by acuity
        transport_acuity = pd.crosstab(self.data['transport_mode'], self.data['acuity_level'], normalize='index') * 100
        transport_acuity.plot(kind='bar', ax=ax3, colormap='RdYlBu_r', alpha=0.8)
        ax3.set_title('Patient Acuity by Transportation Mode', fontsize=16, fontweight='bold', pad=20)
        ax3.set_ylabel('Percentage of Patients (%)', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Transportation Mode', fontsize=12, fontweight='bold')
        ax3.legend(title='Acuity Level', title_fontsize=12)
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(axis='y', alpha=0.3)
        
        # Waiting time by transport mode
        sns.boxplot(data=self.data, x='transport_mode', y='waiting_time_min', 
                   palette=colors[:len(transport_counts)], ax=ax4)
        ax4.set_title('Waiting Time Distribution by Transportation Mode', fontsize=16, fontweight='bold', pad=20)
        ax4.set_ylabel('Waiting Time (minutes)', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Transportation Mode', fontsize=12, fontweight='bold')
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_8_transport_modes.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nTransportation Analysis:")
        for transport, count in transport_counts.items():
            pct = count / len(self.data) * 100
            avg_distance = self.data[self.data['transport_mode'] == transport]['distance_km'].mean()
            print(f"- {transport}: {count} patients ({pct:.1f}%), Avg Distance: {avg_distance:.1f} km")
    
    def create_scenario_comparisons(self):
        """Create individual scenario comparison visualizations"""
        
        # Prepare data
        scenarios = list(self.scenario_data.keys())
        metrics = ['patients', 'avg_wait', 'bed_util', 'rejection']
        fifo_data = {metric: [self.scenario_data[s]['FIFO'][metric] for s in scenarios] for metric in metrics}
        opt_data = {metric: [self.scenario_data[s]['Optimized'][metric] for s in scenarios] for metric in metrics}
        
        # 1. Average Waiting Time Comparison
        plt.figure(figsize=(14, 8))
        x = np.arange(len(scenarios))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, fifo_data['avg_wait'], width, label='FIFO Strategy', 
                       color='lightcoral', alpha=0.8, edgecolor='black')
        bars2 = plt.bar(x + width/2, opt_data['avg_wait'], width, label='Optimized Strategy',
                       color='lightblue', alpha=0.8, edgecolor='black')
        
        plt.title('Average Waiting Time Comparison by Demand Scenario', fontsize=16, fontweight='bold', pad=20)
        plt.ylabel('Average Waiting Time (minutes)', fontsize=12, fontweight='bold')
        plt.xlabel('Demand Scenario', fontsize=12, fontweight='bold')
        plt.xticks(x, scenarios, rotation=45, ha='right')
        plt.legend(fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                            f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_9_waiting_time_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Patient Throughput Comparison
        plt.figure(figsize=(14, 8))
        
        bars1 = plt.bar(x - width/2, fifo_data['patients'], width, label='FIFO Strategy',
                       color='orange', alpha=0.8, edgecolor='black')
        bars2 = plt.bar(x + width/2, opt_data['patients'], width, label='Optimized Strategy',
                       color='green', alpha=0.8, edgecolor='black')
        
        plt.title('Patient Throughput Comparison by Demand Scenario', fontsize=16, fontweight='bold', pad=20)
        plt.ylabel('Number of Patients Processed', fontsize=12, fontweight='bold')
        plt.xlabel('Demand Scenario', fontsize=12, fontweight='bold')
        plt.xticks(x, scenarios, rotation=45, ha='right')
        plt.legend(fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_10_throughput_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Bed Utilization Comparison
        plt.figure(figsize=(14, 8))
        
        bars1 = plt.bar(x - width/2, fifo_data['bed_util'], width, label='FIFO Strategy',
                       color='purple', alpha=0.8, edgecolor='black')
        bars2 = plt.bar(x + width/2, opt_data['bed_util'], width, label='Optimized Strategy',
                       color='gold', alpha=0.8, edgecolor='black')
        
        plt.title('Bed Utilization Comparison by Demand Scenario', fontsize=16, fontweight='bold', pad=20)
        plt.ylabel('Bed Utilization (%)', fontsize=12, fontweight='bold')
        plt.xlabel('Demand Scenario', fontsize=12, fontweight='bold')
        plt.xticks(x, scenarios, rotation=45, ha='right')
        plt.legend(fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        plt.ylim(0, 100)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                        f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_11_bed_utilization_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 4. Efficiency Matrix (Waiting Time vs Utilization)
        plt.figure(figsize=(12, 10))
        
        # Create scatter plot
        plt.scatter(fifo_data['bed_util'], fifo_data['avg_wait'], 
                   s=200, c='red', alpha=0.7, label='FIFO Strategy', marker='o', edgecolors='black')
        plt.scatter(opt_data['bed_util'], opt_data['avg_wait'], 
                   s=200, c='blue', alpha=0.7, label='Optimized Strategy', marker='s', edgecolors='black')
        
        # Add scenario labels
        for i, scenario in enumerate(scenarios):
            plt.annotate(scenario.split('(')[0].strip(), 
                        (fifo_data['bed_util'][i] + 1, fifo_data['avg_wait'][i] + 1),
                        fontsize=9, fontweight='bold')
            plt.annotate(scenario.split('(')[0].strip(), 
                        (opt_data['bed_util'][i] + 1, opt_data['avg_wait'][i] + 1),
                        fontsize=9, fontweight='bold')
        
        plt.title('Emergency Department Efficiency Matrix:\nWaiting Time vs Bed Utilization', 
                 fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Bed Utilization (%)', fontsize=12, fontweight='bold')
        plt.ylabel('Average Waiting Time (minutes)', fontsize=12, fontweight='bold')
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # Add efficiency zones
        plt.axhspan(0, 30, alpha=0.1, color='green', label='Optimal Wait Time')
        plt.axvspan(70, 85, alpha=0.1, color='blue', label='Optimal Utilization')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/figure_4_12_efficiency_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nScenario Comparison Analysis:")
        for i, scenario in enumerate(scenarios):
            fifo_patients = fifo_data['patients'][i]
            opt_patients = opt_data['patients'][i]
            improvement = ((opt_patients - fifo_patients) / fifo_patients * 100) if fifo_patients > 0 else 0
            print(f"- {scenario}: FIFO={fifo_patients} patients, Optimized={opt_patients} patients, "
                  f"Change={improvement:+.1f}%")
    
    def generate_all_visualizations(self):
        """Generate all individual visualizations"""
        print("Generating individual visualizations for Nigerian Emergency Department Analysis...")
        print("=" * 80)
        
        # Nigerian ED Patient Demographics
        print("\n1. Creating Age Distribution Analysis...")
        self.create_age_distribution()
        
        print("\n2. Creating Waiting Time by Acuity Analysis...")
        self.create_waiting_time_by_acuity()
        
        print("\n3. Creating Common Conditions Analysis...")
        self.create_common_conditions()
        
        print("\n4. Creating Insurance Coverage Analysis...")
        self.create_insurance_coverage()
        
        print("\n5. Creating Hourly Arrivals Analysis...")
        self.create_hourly_arrivals()
        
        print("\n6. Creating Seasonal Patterns Analysis...")
        self.create_seasonal_patterns()
        
        print("\n7. Creating Cost Distribution Analysis...")
        self.create_cost_distribution()
        
        print("\n8. Creating Transportation Modes Analysis...")
        self.create_transport_modes()
        
        # Scenario Comparisons
        print("\n9. Creating Scenario Comparisons...")
        self.create_scenario_comparisons()
        
        print("\n" + "=" * 80)
        print(f"All visualizations saved to: {os.path.abspath(self.output_dir)}/")
        print("Individual figures created:")
        
        figure_files = [
            "figure_4_1_age_distribution.png",
            "figure_4_2_waiting_time_acuity.png", 
            "figure_4_3_common_conditions.png",
            "figure_4_4_insurance_coverage.png",
            "figure_4_5_hourly_arrivals.png",
            "figure_4_6_seasonal_patterns.png",
            "figure_4_7_cost_distribution.png",
            "figure_4_8_transport_modes.png",
            "figure_4_9_waiting_time_comparison.png",
            "figure_4_10_throughput_comparison.png",
            "figure_4_11_bed_utilization_comparison.png",
            "figure_4_12_efficiency_matrix.png"
        ]
        
        for i, filename in enumerate(figure_files, 1):
            print(f"{i:2}. {filename}")

if __name__ == "__main__":
    # Create visualization generator
    viz_gen = IndividualVisualizationGenerator()
    
    # Generate all visualizations
    viz_gen.generate_all_visualizations()
    
    print("\nVisualization generation complete!")
    print("You can now use these individual figures in your thesis document.")
