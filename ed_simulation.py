import simpy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
import os

class EmergencyDepartmentSimulation:
    """
    Discrete Event Simulation for Emergency Department Bed Allocation
    Implements both FIFO and Optimized allocation strategies
    """
    
    def __init__(self, num_beds=38, simulation_time=24*60, strategy='fifo'):
        """
        Initialize the ED simulation
        
        Args:
            num_beds (int): Total number of beds available
            simulation_time (int): Simulation time in minutes
            strategy (str): 'fifo' or 'optimized'
        """
        self.num_beds = num_beds
        self.simulation_time = simulation_time
        self.strategy = strategy
        self.reserved_bed_ratio = 0.6  # 60% reserved for critical patients
        
        # Results tracking
        self.results = {
            'patients': [],
            'waiting_times': [],
            'queue_lengths': [],
            'bed_utilization': [],
            'rejected_patients': 0,
            'total_patients': 0
        }
        
    def setup_simulation(self, env):
        """Setup simulation environment and resources"""
        self.env = env
        
        if self.strategy == 'optimized':
            # Split beds into reserved and general
            self.reserved_beds = simpy.Resource(env, capacity=int(self.num_beds * self.reserved_bed_ratio))
            self.general_beds = simpy.Resource(env, capacity=self.num_beds - int(self.num_beds * self.reserved_bed_ratio))
        else:
            # All beds in single pool for FIFO
            self.beds = simpy.Resource(env, capacity=self.num_beds)
    
    def patient_generator(self, env, arrival_params):
        """Generate patients according to arrival patterns"""
        patient_id = 0
        
        while True:
            # Generate inter-arrival time (exponential distribution)
            inter_arrival = np.random.exponential(arrival_params['mean_inter_arrival'])
            yield env.timeout(inter_arrival)
            
            # Generate patient
            patient = self.generate_patient(patient_id)
            patient_id += 1
            
            # Start patient process
            env.process(self.patient_process(env, patient))
    
    def generate_patient(self, patient_id):
        """Generate a patient with realistic characteristics"""
        # Acuity level (1=critical, 5=non-urgent)
        acuity = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.15, 0.25, 0.35, 0.20])
        
        # Treatment time based on acuity
        if acuity <= 2:  # Critical/Urgent
            treatment_time = np.random.lognormal(4.0, 0.7)  # 45-120 minutes
            is_critical = True
        else:  # Less urgent
            treatment_time = np.random.lognormal(3.2, 0.6)  # 20-60 minutes
            is_critical = False
        
        treatment_time = max(10, int(treatment_time))  # Minimum 10 minutes
        
        return {
            'id': patient_id,
            'arrival_time': self.env.now,
            'acuity': acuity,
            'treatment_time': treatment_time,
            'is_critical': is_critical,
            'wait_start': self.env.now,
            'treatment_start': None,
            'departure_time': None,
            'waiting_time': 0,
            'rejected': False
        }
    
    def patient_process(self, env, patient):
        """Process a patient through the ED"""
        self.results['total_patients'] += 1
        arrival_time = env.now
        
        # Record queue length at arrival
        if self.strategy == 'optimized':
            queue_length = len(self.reserved_beds.queue) + len(self.general_beds.queue)
        else:
            queue_length = len(self.beds.queue)
        
        self.results['queue_lengths'].append({
            'time': env.now,
            'length': queue_length
        })
        
        # Bed allocation based on strategy
        if self.strategy == 'optimized':
            yield env.process(self.optimized_bed_allocation(env, patient))
        else:
            yield env.process(self.fifo_bed_allocation(env, patient))
        
        # Record patient results
        self.results['patients'].append(patient.copy())
        if not patient['rejected']:
            self.results['waiting_times'].append(patient['waiting_time'])
    
    def fifo_bed_allocation(self, env, patient):
        """FIFO bed allocation strategy"""
        with self.beds.request() as request:
            # Wait for bed
            yield request
            
            # Calculate waiting time
            wait_time = env.now - patient['wait_start']
            patient['waiting_time'] = wait_time
            patient['treatment_start'] = env.now
            
            # Treatment
            yield env.timeout(patient['treatment_time'])
            
            # Departure
            patient['departure_time'] = env.now
    
    def optimized_bed_allocation(self, env, patient):
        """Optimized bed allocation strategy based on priority and treatment time"""
        if patient['is_critical']:
            # Critical patients: try reserved beds first, then general
            reserved_request = self.reserved_beds.request()
            general_request = self.general_beds.request()
            
            # Wait for either bed type
            result = yield reserved_request | general_request
            
            if reserved_request in result:
                # Got reserved bed
                general_request.cancel()
                used_bed = 'reserved'
                bed_resource = reserved_request
            else:
                # Got general bed
                reserved_request.cancel()
                used_bed = 'general'
                bed_resource = general_request
        else:
            # Non-critical patients: evaluate if they should get a bed
            if self.should_allocate_bed(patient):
                # Try general beds only
                bed_resource = self.general_beds.request()
                result = yield bed_resource
                used_bed = 'general'
            else:
                # Reject patient
                patient['rejected'] = True
                patient['waiting_time'] = 0
                self.results['rejected_patients'] += 1
                return
        
        # Calculate waiting time
        wait_time = env.now - patient['wait_start']
        patient['waiting_time'] = wait_time
        patient['treatment_start'] = env.now
        
        # Treatment
        yield env.timeout(patient['treatment_time'])
        
        # Release bed
        if used_bed == 'reserved':
            self.reserved_beds.release(bed_resource)
        else:
            self.general_beds.release(bed_resource)
        
        # Departure
        patient['departure_time'] = env.now
    
    def should_allocate_bed(self, patient):
        """
        Decide if a non-critical patient should get a bed based on:
        - Current bed availability
        - Patient's treatment time
        - Average arrival and treatment rates
        """
        # Get current bed usage
        if self.strategy == 'optimized':
            total_in_use = (self.reserved_beds.capacity - len(self.reserved_beds.users) + 
                           self.general_beds.capacity - len(self.general_beds.users))
            total_capacity = self.reserved_beds.capacity + self.general_beds.capacity
        else:
            total_in_use = self.beds.capacity - len(self.beds.users)
            total_capacity = self.beds.capacity
        
        utilization = (total_capacity - total_in_use) / total_capacity
        
        # More lenient allocation when utilization is low
        if utilization < 0.5:  # Less than 50% occupied
            return True
        elif utilization < 0.8:  # 50-80% occupied
            # Consider treatment time vs arrival pattern
            return patient['treatment_time'] < 45  # Only short treatments
        else:  # > 80% occupied
            return patient['treatment_time'] < 20  # Only very short treatments
    
    def run_simulation(self, arrival_params):
        """Run the complete simulation"""
        print(f"Running {self.strategy.upper()} simulation...")
        
        # Create environment
        env = simpy.Environment()
        
        # Setup resources
        self.setup_simulation(env)
        
        # Start patient arrival process
        env.process(self.patient_generator(env, arrival_params))
        
        # Run simulation
        env.run(until=self.simulation_time)
        
        # Calculate final statistics
        self.calculate_statistics()
        
        return self.results
    
    def calculate_statistics(self):
        """Calculate simulation statistics"""
        patients_df = pd.DataFrame(self.results['patients'])
        
        if len(patients_df) > 0:
            # Basic statistics
            self.results['stats'] = {
                'total_patients': len(patients_df),
                'treated_patients': len(patients_df[~patients_df['rejected']]),
                'rejected_patients': len(patients_df[patients_df['rejected']]),
                'rejection_rate': len(patients_df[patients_df['rejected']]) / len(patients_df),
                'average_waiting_time': patients_df[~patients_df['rejected']]['waiting_time'].mean(),
                'max_waiting_time': patients_df[~patients_df['rejected']]['waiting_time'].max(),
                'median_waiting_time': patients_df[~patients_df['rejected']]['waiting_time'].median(),
                'patients_with_wait': len(patients_df[(~patients_df['rejected']) & (patients_df['waiting_time'] > 0)]),
                'max_queue_length': max([q['length'] for q in self.results['queue_lengths']] + [0])
            }
        else:
            self.results['stats'] = {}

class EDSimulationAnalyzer:
    """Analyze and visualize simulation results"""
    
    def __init__(self, results_dir="data/analysis"):
        self.results_dir = results_dir
        if not os.path.exists(results_dir):
            os.makedirs(results_dir)
    
    def compare_strategies(self, fifo_results, optimized_results):
        """Compare FIFO vs Optimized strategies"""
        print("\n" + "="*60)
        print("SIMULATION RESULTS COMPARISON")
        print("="*60)
        
        fifo_stats = fifo_results['stats']
        opt_stats = optimized_results['stats']
        
        print(f"{'Metric':<30} {'FIFO':<15} {'Optimized':<15} {'Improvement':<15}")
        print("-" * 75)
        
        metrics = [
            ('Total Patients', 'total_patients', ''),
            ('Treated Patients', 'treated_patients', ''),
            ('Rejected Patients', 'rejected_patients', ''),
            ('Rejection Rate', 'rejection_rate', '%'),
            ('Avg Waiting Time', 'average_waiting_time', ' min'),
            ('Max Waiting Time', 'max_waiting_time', ' min'),
            ('Median Waiting Time', 'median_waiting_time', ' min'),
            ('Patients with Wait', 'patients_with_wait', ''),
            ('Max Queue Length', 'max_queue_length', '')
        ]
        
        for metric_name, metric_key, unit in metrics:
            fifo_val = fifo_stats.get(metric_key, 0)
            opt_val = opt_stats.get(metric_key, 0)
            
            if metric_key in ['rejection_rate']:
                fifo_display = f"{fifo_val:.1%}"
                opt_display = f"{opt_val:.1%}"
                improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
            elif 'time' in metric_key:
                fifo_display = f"{fifo_val:.1f}{unit}"
                opt_display = f"{opt_val:.1f}{unit}"
                improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
            else:
                fifo_display = f"{fifo_val}{unit}"
                opt_display = f"{opt_val}{unit}"
                if metric_key in ['rejected_patients', 'patients_with_wait', 'max_queue_length']:
                    improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
                else:
                    improvement = "N/A"
            
            print(f"{metric_name:<30} {fifo_display:<15} {opt_display:<15} {improvement:<15}")
        
        # Save comparison to file
        comparison_file = os.path.join(self.results_dir, 'strategy_comparison.txt')
        with open(comparison_file, 'w') as f:
            f.write("EMERGENCY DEPARTMENT SIMULATION RESULTS COMPARISON\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"{'Metric':<30} {'FIFO':<15} {'Optimized':<15} {'Improvement':<15}\n")
            f.write("-" * 75 + "\n")
            
            for metric_name, metric_key, unit in metrics:
                fifo_val = fifo_stats.get(metric_key, 0)
                opt_val = opt_stats.get(metric_key, 0)
                
                if metric_key in ['rejection_rate']:
                    fifo_display = f"{fifo_val:.1%}"
                    opt_display = f"{opt_val:.1%}"
                    improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
                elif 'time' in metric_key:
                    fifo_display = f"{fifo_val:.1f}{unit}"
                    opt_display = f"{opt_val:.1f}{unit}"
                    improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
                else:
                    fifo_display = f"{fifo_val}{unit}"
                    opt_display = f"{opt_val}{unit}"
                    if metric_key in ['rejected_patients', 'patients_with_wait', 'max_queue_length']:
                        improvement = f"{((fifo_val - opt_val) / fifo_val * 100):.1f}%" if fifo_val > 0 else "N/A"
                    else:
                        improvement = "N/A"
                
                f.write(f"{metric_name:<30} {fifo_display:<15} {opt_display:<15} {improvement:<15}\n")
        
        print(f"\n✅ Detailed comparison saved to: {comparison_file}")
    
    def create_visualizations(self, fifo_results, optimized_results):
        """Create comprehensive visualizations"""
        print("Creating visualizations...")
        
        # Set style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Emergency Department Simulation Results: FIFO vs Optimized', fontsize=16, fontweight='bold')
        
        # 1. Waiting Time Distribution
        self._plot_waiting_time_distribution(axes[0, 0], fifo_results, optimized_results)
        
        # 2. Queue Length Over Time
        self._plot_queue_length(axes[0, 1], fifo_results, optimized_results)
        
        # 3. Key Metrics Comparison
        self._plot_metrics_comparison(axes[0, 2], fifo_results, optimized_results)
        
        # 4. Patient Flow Timeline
        self._plot_patient_timeline(axes[1, 0], fifo_results, optimized_results)
        
        # 5. Acuity Level Analysis
        self._plot_acuity_analysis(axes[1, 1], fifo_results, optimized_results)
        
        # 6. Performance Summary
        self._plot_performance_summary(axes[1, 2], fifo_results, optimized_results)
        
        plt.tight_layout()
        viz_file = os.path.join(self.results_dir, 'simulation_results_visualization.png')
        plt.savefig(viz_file, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ Visualizations saved to: {viz_file}")
    
    def _plot_waiting_time_distribution(self, ax, fifo_results, opt_results):
        """Plot waiting time distributions"""
        fifo_times = [p['waiting_time'] for p in fifo_results['patients'] if not p['rejected']]
        opt_times = [p['waiting_time'] for p in opt_results['patients'] if not p['rejected']]
        
        ax.hist(fifo_times, bins=20, alpha=0.7, label='FIFO', color='red', edgecolor='black')
        ax.hist(opt_times, bins=20, alpha=0.7, label='Optimized', color='green', edgecolor='black')
        ax.set_xlabel('Waiting Time (minutes)')
        ax.set_ylabel('Number of Patients')
        ax.set_title('Waiting Time Distribution')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_queue_length(self, ax, fifo_results, opt_results):
        """Plot queue length over time"""
        fifo_queue = fifo_results['queue_lengths']
        opt_queue = opt_results['queue_lengths']
        
        if fifo_queue:
            fifo_times = [q['time'] for q in fifo_queue]
            fifo_lengths = [q['length'] for q in fifo_queue]
            ax.plot(fifo_times, fifo_lengths, label='FIFO', color='red', linewidth=2)
        
        if opt_queue:
            opt_times = [q['time'] for q in opt_queue]
            opt_lengths = [q['length'] for q in opt_queue]
            ax.plot(opt_times, opt_lengths, label='Optimized', color='green', linewidth=2)
        
        ax.set_xlabel('Time (minutes)')
        ax.set_ylabel('Queue Length')
        ax.set_title('Queue Length Over Time')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_metrics_comparison(self, ax, fifo_results, opt_results):
        """Plot key metrics comparison"""
        metrics = ['Avg Wait Time', 'Max Queue', 'Rejection Rate', 'Patients w/ Wait']
        
        fifo_values = [
            fifo_results['stats'].get('average_waiting_time', 0),
            fifo_results['stats'].get('max_queue_length', 0),
            fifo_results['stats'].get('rejection_rate', 0) * 100,
            fifo_results['stats'].get('patients_with_wait', 0)
        ]
        
        opt_values = [
            opt_results['stats'].get('average_waiting_time', 0),
            opt_results['stats'].get('max_queue_length', 0),
            opt_results['stats'].get('rejection_rate', 0) * 100,
            opt_results['stats'].get('patients_with_wait', 0)
        ]
        
        x = np.arange(len(metrics))
        width = 0.35
        
        ax.bar(x - width/2, fifo_values, width, label='FIFO', color='red', alpha=0.7)
        ax.bar(x + width/2, opt_values, width, label='Optimized', color='green', alpha=0.7)
        
        ax.set_xlabel('Metrics')
        ax.set_ylabel('Values')
        ax.set_title('Key Metrics Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(metrics, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_patient_timeline(self, ax, fifo_results, opt_results):
        """Plot patient processing timeline"""
        # Sample first 50 patients for visibility
        fifo_patients = fifo_results['patients'][:50]
        
        for i, patient in enumerate(fifo_patients):
            if not patient['rejected']:
                start = patient['arrival_time']
                wait = patient['waiting_time']
                treatment = patient['treatment_time']
                
                # Waiting time (red)
                if wait > 0:
                    ax.barh(i, wait, left=start, color='red', alpha=0.6, height=0.8)
                
                # Treatment time (blue)
                ax.barh(i, treatment, left=start + wait, color='blue', alpha=0.6, height=0.8)
        
        ax.set_xlabel('Time (minutes)')
        ax.set_ylabel('Patient ID')
        ax.set_title('Patient Timeline (FIFO - First 50 patients)')
        ax.grid(True, alpha=0.3)
    
    def _plot_acuity_analysis(self, ax, fifo_results, opt_results):
        """Plot analysis by acuity level"""
        acuity_levels = [1, 2, 3, 4, 5]
        
        fifo_wait_by_acuity = []
        opt_wait_by_acuity = []
        
        for acuity in acuity_levels:
            fifo_waits = [p['waiting_time'] for p in fifo_results['patients'] 
                         if p['acuity'] == acuity and not p['rejected']]
            opt_waits = [p['waiting_time'] for p in opt_results['patients'] 
                        if p['acuity'] == acuity and not p['rejected']]
            
            fifo_wait_by_acuity.append(np.mean(fifo_waits) if fifo_waits else 0)
            opt_wait_by_acuity.append(np.mean(opt_waits) if opt_waits else 0)
        
        x = np.arange(len(acuity_levels))
        width = 0.35
        
        ax.bar(x - width/2, fifo_wait_by_acuity, width, label='FIFO', color='red', alpha=0.7)
        ax.bar(x + width/2, opt_wait_by_acuity, width, label='Optimized', color='green', alpha=0.7)
        
        ax.set_xlabel('Acuity Level (1=Critical, 5=Non-urgent)')
        ax.set_ylabel('Average Waiting Time (minutes)')
        ax.set_title('Average Waiting Time by Acuity Level')
        ax.set_xticks(x)
        ax.set_xticklabels(acuity_levels)
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_performance_summary(self, ax, fifo_results, opt_results):
        """Plot performance summary radar chart"""
        # Normalize metrics for radar chart
        categories = ['Wait Time', 'Queue Length', 'Rejection Rate', 'Efficiency']
        
        # Get raw values
        fifo_wait = fifo_results['stats'].get('average_waiting_time', 0)
        opt_wait = opt_results['stats'].get('average_waiting_time', 0)
        
        fifo_queue = fifo_results['stats'].get('max_queue_length', 0)
        opt_queue = opt_results['stats'].get('max_queue_length', 0)
        
        fifo_rejection = fifo_results['stats'].get('rejection_rate', 0)
        opt_rejection = opt_results['stats'].get('rejection_rate', 0)
        
        # Calculate efficiency (inverse of waiting time)
        fifo_efficiency = 1 / (fifo_wait + 1)
        opt_efficiency = 1 / (opt_wait + 1)
        
        # Normalize (lower is better for wait, queue, rejection)
        max_wait = max(fifo_wait, opt_wait) or 1
        max_queue = max(fifo_queue, opt_queue) or 1
        max_rejection = max(fifo_rejection, opt_rejection) or 1
        max_efficiency = max(fifo_efficiency, opt_efficiency) or 1
        
        fifo_normalized = [
            1 - (fifo_wait / max_wait),
            1 - (fifo_queue / max_queue),
            1 - (fifo_rejection / max_rejection),
            fifo_efficiency / max_efficiency
        ]
        
        opt_normalized = [
            1 - (opt_wait / max_wait),
            1 - (opt_queue / max_queue),
            1 - (opt_rejection / max_rejection),
            opt_efficiency / max_efficiency
        ]
        
        # Simple bar chart instead of radar
        x = np.arange(len(categories))
        width = 0.35
        
        ax.bar(x - width/2, fifo_normalized, width, label='FIFO', color='red', alpha=0.7)
        ax.bar(x + width/2, opt_normalized, width, label='Optimized', color='green', alpha=0.7)
        
        ax.set_xlabel('Performance Metrics')
        ax.set_ylabel('Normalized Score (Higher is Better)')
        ax.set_title('Overall Performance Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 1)

def main():
    """Main function to run simulation comparison"""
    print("🏥 Emergency Department Simulation System")
    print("=" * 50)
    
    # Load simulation parameters (use default if file doesn't exist)
    try:
        with open('data/processed/simulation_parameters.json', 'r') as f:
            params = json.load(f)
        arrival_params = {
            'mean_inter_arrival': 60 / (params['average_arrival_rate'] / 24)  # minutes between arrivals
        }
    except:
        print("⚠️  Using default parameters (run data_collector.py first for real parameters)")
        arrival_params = {
            'mean_inter_arrival': 15  # 15 minutes between arrivals on average
        }
    
    # Simulation settings
    NUM_BEDS = 38
    SIMULATION_TIME = 24 * 60  # 24 hours in minutes
    
    print(f"Simulation Settings:")
    print(f"- Total beds: {NUM_BEDS}")
    print(f"- Simulation time: {SIMULATION_TIME/60:.1f} hours")
    print(f"- Mean inter-arrival time: {arrival_params['mean_inter_arrival']:.1f} minutes")
    
    # Run FIFO simulation
    print("\n1. Running FIFO simulation...")
    fifo_sim = EmergencyDepartmentSimulation(
        num_beds=NUM_BEDS,
        simulation_time=SIMULATION_TIME,
        strategy='fifo'
    )
    fifo_results = fifo_sim.run_simulation(arrival_params)
    
    # Run Optimized simulation
    print("\n2. Running Optimized simulation...")
    opt_sim = EmergencyDepartmentSimulation(
        num_beds=NUM_BEDS,
        simulation_time=SIMULATION_TIME,
        strategy='optimized'
    )
    opt_results = opt_sim.run_simulation(arrival_params)
    
    # Analyze results
    print("\n3. Analyzing results...")
    analyzer = EDSimulationAnalyzer()
    analyzer.compare_strategies(fifo_results, opt_results)
    
    # Create visualizations
    print("\n4. Creating visualizations...")
    analyzer.create_visualizations(fifo_results, opt_results)
    
    # Save detailed results
    results_file = os.path.join('data/analysis', 'simulation_results.json')
    with open(results_file, 'w') as f:
        json.dump({
            'fifo': fifo_results,
            'optimized': opt_results,
            'parameters': arrival_params,
            'timestamp': datetime.now().isoformat()
        }, f, indent=2, default=str)
    
    print(f"\n✅ Simulation complete!")
    print(f"📁 Results saved in: data/analysis/")
    print(f"📊 Detailed results: {results_file}")

if __name__ == "__main__":
    main()
