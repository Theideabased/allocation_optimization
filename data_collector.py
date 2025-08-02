import pandas as pd
import numpy as np
import requests
import os
from datetime import datetime, timedelta
import json
import matplotlib.pyplot as plt
import seaborn as sns

class EmergencyDepartmentDataCollector:
    """
    A comprehensive data collector for emergency department datasets
    """
    
    def __init__(self, base_dir="data"):
        """Initialize the data collector with base directory for storing data"""
        self.base_dir = base_dir
        self.ensure_data_directory()
        self.data_sources = {
            'california_ed': 'https://data.chhs.ca.gov/dataset/7fb6eb5e-0f39-4d52-a0c5-8d638b550c24/resource/929362c5-513b-4e89-8a9e-b34834a3004d/download/ed_combine_2021-2023.xlsx',
            'hcup_data_info': 'https://www.hcup-us.ahrq.gov/nedsoverview.jsp',
            'mimic_info': 'https://physionet.org/content/mimiciv/'
        }
    
    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)
        
        # Create subdirectories for different data types
        subdirs = ['raw', 'processed', 'synthetic', 'analysis', 'visualizations']
        for subdir in subdirs:
            path = os.path.join(self.base_dir, subdir)
            if not os.path.exists(path):
                os.makedirs(path)
    
    def download_california_ed_data(self):
        """Download California Emergency Department Volume and Capacity data"""
        print("Downloading California ED data...")
        try:
            url = self.data_sources['california_ed']
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Save raw data
            filename = os.path.join(self.base_dir, 'raw', 'california_ed_2021_2023.xlsx')
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"✅ California ED data downloaded: {filename}")
            
            # Process the data
            df = pd.read_excel(filename)
            processed_file = os.path.join(self.base_dir, 'processed', 'california_ed_processed.csv')
            df.to_csv(processed_file, index=False)
            
            print(f"✅ Data processed and saved: {processed_file}")
            return df
            
        except Exception as e:
            print(f"❌ Error downloading California ED data: {e}")
            return None
    
    def generate_synthetic_patient_data(self, num_patients=1000, simulation_days=30):
        """
        Generate synthetic emergency department patient data based on realistic parameters
        """
        print(f"Generating synthetic data for {num_patients} patients over {simulation_days} days...")
        
        np.random.seed(42)  # For reproducibility
        
        # Time parameters
        start_date = datetime(2024, 1, 1)
        
        # Patient arrival patterns (more arrivals during day shift and weekends)
        patients = []
        
        for i in range(num_patients):
            # Generate arrival time with realistic patterns
            day_offset = np.random.randint(0, simulation_days)
            hour = np.random.choice(24, p=self._get_hourly_arrival_probabilities())
            minute = np.random.randint(0, 60)
            second = np.random.randint(0, 60)
            
            arrival_time = start_date + timedelta(days=day_offset, hours=hour, minutes=minute, seconds=second)
            
            # Generate patient characteristics
            age = np.random.gamma(3, 20)  # Age distribution
            age = min(100, max(0, int(age)))
            
            gender = np.random.choice(['M', 'F'], p=[0.48, 0.52])
            
            # Acuity level (1=most critical, 5=least critical)
            acuity = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.15, 0.25, 0.35, 0.20])
            
            # Treatment time based on acuity (in minutes)
            if acuity == 1:  # Critical
                treatment_time = np.random.lognormal(4.5, 0.8)  # ~90-200 minutes
            elif acuity == 2:  # Urgent
                treatment_time = np.random.lognormal(4.0, 0.7)  # ~45-120 minutes
            elif acuity == 3:  # Less urgent
                treatment_time = np.random.lognormal(3.5, 0.6)  # ~25-80 minutes
            elif acuity == 4:  # Non-urgent
                treatment_time = np.random.lognormal(3.0, 0.5)  # ~15-50 minutes
            else:  # Fast track
                treatment_time = np.random.lognormal(2.5, 0.4)  # ~10-30 minutes
            
            treatment_time = max(5, int(treatment_time))  # Minimum 5 minutes
            
            # Disposition (what happens after treatment)
            if acuity <= 2:
                disposition = np.random.choice(['Admit', 'Discharge', 'Transfer'], p=[0.7, 0.25, 0.05])
            else:
                disposition = np.random.choice(['Admit', 'Discharge', 'Transfer'], p=[0.2, 0.75, 0.05])
            
            # Arrival mode
            if acuity <= 2:
                arrival_mode = np.random.choice(['Ambulance', 'Walk-in', 'Police'], p=[0.7, 0.25, 0.05])
            else:
                arrival_mode = np.random.choice(['Ambulance', 'Walk-in', 'Police'], p=[0.2, 0.78, 0.02])
            
            patients.append({
                'patient_id': f'P_{i+1:05d}',
                'arrival_time': arrival_time,
                'age': age,
                'gender': gender,
                'acuity_level': acuity,
                'estimated_treatment_time': treatment_time,
                'arrival_mode': arrival_mode,
                'disposition': disposition,
                'chief_complaint': self._generate_chief_complaint(acuity)
            })
        
        # Convert to DataFrame and sort by arrival time
        df = pd.DataFrame(patients)
        df = df.sort_values('arrival_time').reset_index(drop=True)
        
        # Add calculated fields
        df['day_of_week'] = df['arrival_time'].dt.day_name()
        df['hour_of_day'] = df['arrival_time'].dt.hour
        df['is_weekend'] = df['arrival_time'].dt.dayofweek >= 5
        
        # Save synthetic data
        filename = os.path.join(self.base_dir, 'synthetic', 'synthetic_patient_data.csv')
        df.to_csv(filename, index=False)
        
        print(f"✅ Synthetic data generated: {filename}")
        print(f"   - Total patients: {len(df)}")
        print(f"   - Date range: {df['arrival_time'].min()} to {df['arrival_time'].max()}")
        print(f"   - Acuity distribution: {df['acuity_level'].value_counts().sort_index().to_dict()}")
        
        return df
    
    def _get_hourly_arrival_probabilities(self):
        """Return realistic hourly arrival probabilities for ED patients"""
        # Based on typical ED arrival patterns (more during day/evening)
        hourly_probs = [
            0.025, 0.020, 0.018, 0.015, 0.020, 0.025,  # 00-05: Night hours (low)
            0.030, 0.040, 0.050, 0.055, 0.060, 0.065,  # 06-11: Morning increase
            0.070, 0.075, 0.070, 0.065, 0.060, 0.055,  # 12-17: Afternoon peak
            0.050, 0.045, 0.040, 0.035, 0.030, 0.025   # 18-23: Evening decline
        ]
        return np.array(hourly_probs) / np.sum(hourly_probs)
    
    def _generate_chief_complaint(self, acuity):
        """Generate realistic chief complaints based on acuity level"""
        complaints = {
            1: ['Chest Pain', 'Severe Trauma', 'Cardiac Arrest', 'Stroke', 'Severe Breathing Problems'],
            2: ['Moderate Trauma', 'Severe Pain', 'High Fever', 'Severe Headache', 'Suspected Fracture'],
            3: ['Abdominal Pain', 'Minor Trauma', 'Moderate Pain', 'Flu Symptoms', 'Allergic Reaction'],
            4: ['Cold Symptoms', 'Minor Cuts', 'Routine Check', 'Prescription Refill', 'Minor Pain'],
            5: ['Routine Follow-up', 'Minor Complaints', 'Health Questions', 'Minor Skin Issues']
        }
        return np.random.choice(complaints[acuity])
    
    def process_your_aande_data(self, filepath=None):
        """
        Process your collected A&E department data from the Word document
        """
        print("Processing your A&E department data...")
        
        # Based on your document, extract the data
        raw_data = [
            # Date: 23/12/24
            {'date': '2024-12-23', 'arrival_time': '12:50', 'treatment_end_time': '13:55'},
            {'date': '2024-12-23', 'arrival_time': '14:50', 'treatment_end_time': '16:40'},
            {'date': '2024-12-23', 'arrival_time': '15:01', 'treatment_end_time': '15:59'},
            {'date': '2024-12-23', 'arrival_time': '15:15', 'treatment_end_time': '16:15'},
            {'date': '2024-12-23', 'arrival_time': '15:25', 'treatment_end_time': '16:02'},
            {'date': '2024-12-23', 'arrival_time': '15:40', 'treatment_end_time': '17:09'},
            {'date': '2024-12-23', 'arrival_time': '16:48', 'treatment_end_time': '17:30'},
            
            # Date: 24/12/24
            {'date': '2024-12-24', 'arrival_time': '10:30', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-24', 'arrival_time': '11:08', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-24', 'arrival_time': '11:52', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-24', 'arrival_time': '13:15', 'treatment_end_time': '13:44'},
            {'date': '2024-12-24', 'arrival_time': '13:57', 'treatment_end_time': '15:01'},
            {'date': '2024-12-24', 'arrival_time': '14:20', 'treatment_end_time': '15:18'},
            {'date': '2024-12-24', 'arrival_time': '14:25', 'treatment_end_time': '15:11'},
            
            # Date: 25/12/24
            {'date': '2024-12-25', 'arrival_time': '09:05', 'treatment_end_time': '11:11'},
            {'date': '2024-12-25', 'arrival_time': '10:30', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-25', 'arrival_time': '10:50', 'treatment_end_time': '11:55'},
            {'date': '2024-12-25', 'arrival_time': '11:37', 'treatment_end_time': None},  # No bed space
            {'date': '2024-12-25', 'arrival_time': '12:22', 'treatment_end_time': None},  # No bed space
            {'date': '2024-12-25', 'arrival_time': '13:33', 'treatment_end_time': None},  # No bed space
            {'date': '2024-12-25', 'arrival_time': '13:59', 'treatment_end_time': None},  # No bed space
            
            # Date: 27/12/24
            {'date': '2024-12-27', 'arrival_time': '08:50', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-27', 'arrival_time': '09:55', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-27', 'arrival_time': '10:10', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-27', 'arrival_time': '11:12', 'treatment_end_time': None},  # No admission
            {'date': '2024-12-27', 'arrival_time': '11:34', 'treatment_end_time': '11:57'},
            {'date': '2024-12-27', 'arrival_time': '12:00', 'treatment_end_time': '11:58'},
            {'date': '2024-12-27', 'arrival_time': '12:29', 'treatment_end_time': None},  # No bed space
            {'date': '2024-12-27', 'arrival_time': '13:10', 'treatment_end_time': None},  # No bed space
            {'date': '2024-12-27', 'arrival_time': '13:29', 'treatment_end_time': None},  # No bed space
        ]
        
        # Process the data
        patients = []
        for i, record in enumerate(raw_data):
            # Parse datetime
            date_str = record['date']
            time_str = record['arrival_time']
            
            arrival_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            
            # Calculate treatment time if available
            treatment_time = None
            waiting_time = 0
            bed_assigned = False
            
            if record['treatment_end_time']:
                treatment_end = datetime.strptime(f"{date_str} {record['treatment_end_time']}", "%Y-%m-%d %H:%M")
                # Handle day rollover
                if treatment_end < arrival_datetime:
                    treatment_end += timedelta(days=1)
                
                treatment_time = (treatment_end - arrival_datetime).total_seconds() / 60  # minutes
                bed_assigned = True
            
            patients.append({
                'patient_id': f'AANDE_{i+1:03d}',
                'arrival_time': arrival_datetime,
                'treatment_time_minutes': treatment_time,
                'bed_assigned': bed_assigned,
                'waiting_time_minutes': waiting_time,
                'no_bed_space': record['treatment_end_time'] is None,
                'date': record['date'],
                'day_of_week': arrival_datetime.strftime('%A')
            })
        
        df = pd.DataFrame(patients)
        
        # Save processed A&E data
        filename = os.path.join(self.base_dir, 'processed', 'aande_department_data.csv')
        df.to_csv(filename, index=False)
        
        print(f"✅ A&E data processed: {filename}")
        print(f"   - Total records: {len(df)}")
        print(f"   - Patients with beds assigned: {df['bed_assigned'].sum()}")
        print(f"   - Patients with no bed space: {df['no_bed_space'].sum()}")
        print(f"   - Average treatment time: {df[df['treatment_time_minutes'].notna()]['treatment_time_minutes'].mean():.1f} minutes")
        
        return df
    
    def create_simulation_parameters(self, data_df):
        """
        Extract simulation parameters from processed data
        """
        print("Extracting simulation parameters...")
        
        # Calculate arrival rates by hour
        data_df['hour'] = pd.to_datetime(data_df['arrival_time']).dt.hour
        hourly_arrivals = data_df.groupby('hour').size()
        
        # Calculate treatment time distribution
        treatment_times = data_df[data_df['treatment_time_minutes'].notna()]['treatment_time_minutes']
        
        # Calculate bed occupancy and utilization
        bed_utilization = data_df['bed_assigned'].mean()
        
        parameters = {
            'total_beds': 38,  # From your document
            'average_arrival_rate': len(data_df) / 5,  # patients per day (5 days of data)
            'hourly_arrival_pattern': hourly_arrivals.to_dict(),
            'treatment_time_stats': {
                'mean': treatment_times.mean(),
                'std': treatment_times.std(),
                'min': treatment_times.min(),
                'max': treatment_times.max(),
                'median': treatment_times.median()
            },
            'bed_utilization': bed_utilization,
            'rejection_rate': data_df['no_bed_space'].mean(),
            'peak_hours': hourly_arrivals.idxmax(),
            'off_peak_hours': hourly_arrivals.idxmin()
        }
        
        # Save parameters
        params_file = os.path.join(self.base_dir, 'processed', 'simulation_parameters.json')
        with open(params_file, 'w') as f:
            json.dump(parameters, f, indent=2, default=str)
        
        print(f"✅ Simulation parameters saved: {params_file}")
        print(f"   - Average arrival rate: {parameters['average_arrival_rate']:.1f} patients/day")
        print(f"   - Average treatment time: {parameters['treatment_time_stats']['mean']:.1f} minutes")
        print(f"   - Bed utilization: {parameters['bed_utilization']:.1%}")
        print(f"   - Rejection rate: {parameters['rejection_rate']:.1%}")
        
        return parameters
    
    def generate_analysis_report(self):
        """Generate a comprehensive analysis report of collected data"""
        print("Generating analysis report...")
        
        report_path = os.path.join(self.base_dir, 'analysis', 'data_analysis_report.md')
        
        report_content = f"""
# Emergency Department Data Analysis Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Data Summary
This report analyzes the collected emergency department data for bed allocation optimization.

## Available Datasets
1. **A&E Department Data**: {len(pd.read_csv(os.path.join(self.base_dir, 'processed', 'aande_department_data.csv')) if os.path.exists(os.path.join(self.base_dir, 'processed', 'aande_department_data.csv')) else [])} records
2. **Synthetic Patient Data**: Available for simulation testing
3. **Simulation Parameters**: Extracted from real data

## Key Findings
- Total beds available: 38
- Data collection period: December 23-27, 2024
- High rejection rate due to bed capacity constraints
- Significant variation in patient arrival patterns

## Recommendations
1. Implement priority-based bed allocation
2. Consider dynamic capacity management
3. Focus on peak hour optimization
4. Develop predictive arrival models

## Next Steps
1. Run discrete event simulation with collected parameters
2. Compare FIFO vs. optimized allocation strategies
3. Generate performance visualizations
4. Validate results with additional data
        """
        
        with open(report_path, 'w') as f:
            f.write(report_content)
        
        print(f"✅ Analysis report generated: {report_path}")

def main():
    """Main function to demonstrate data collection capabilities"""
    print("🏥 Emergency Department Data Collector")
    print("=" * 50)
    
    # Initialize collector
    collector = EmergencyDepartmentDataCollector()
    
    # Process your A&E data
    print("\n1. Processing your A&E department data...")
    aande_data = collector.process_your_aande_data()
    
    # Generate synthetic data for simulation
    print("\n2. Generating synthetic patient data...")
    synthetic_data = collector.generate_synthetic_patient_data(num_patients=500, simulation_days=30)
    
    # Extract simulation parameters
    print("\n3. Extracting simulation parameters...")
    parameters = collector.create_simulation_parameters(aande_data)
    
    # Try to download California data (if internet available)
    print("\n4. Attempting to download California ED data...")
    try:
        ca_data = collector.download_california_ed_data()
    except:
        print("   ⚠️  California data download failed (internet required)")
    
    # Generate analysis report
    print("\n5. Generating analysis report...")
    collector.generate_analysis_report()
    
    print("\n✅ Data collection complete!")
    print(f"📁 All data saved in: {collector.base_dir}/")
    print("\nNext steps:")
    print("- Review the generated datasets")
    print("- Use simulation parameters for your SimPy model")
    print("- Run optimization algorithms")
    print("- Generate performance visualizations")

if __name__ == "__main__":
    main()
