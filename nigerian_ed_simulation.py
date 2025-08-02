#!/usr/bin/env python3
"""
Nigerian Emergency Department Simulation
Discrete Event Simulation for Nigerian Emergency Department Bed Allocation
Uses Nigerian-specific parameters and patterns
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import simpy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
from pathlib import Path

class NigerianEmergencyDepartmentSimulation:
    """
    Nigerian Emergency Department Simulation
    Models emergency department operations in Nigerian hospitals
    """
    
    def __init__(self, num_beds=38, simulation_time=24*60, strategy='fifo', 
                 hospital_type='teaching_hospital', location='Lagos'):
        """
        Initialize Nigerian Emergency Department Simulation
        
        Args:
            num_beds (int): Total number of beds available
            simulation_time (int): Simulation time in minutes
            strategy (str): 'fifo' or 'optimized'
            hospital_type (str): Type of Nigerian hospital
            location (str): Nigerian state/city
        """
        self.num_beds = num_beds
        self.simulation_time = simulation_time
        self.strategy = strategy
        self.hospital_type = hospital_type
        self.location = location
        
        # Nigerian-specific parameters
        self.load_nigerian_parameters()
        
        # Results tracking
        self.results = {
            'patients': [],
            'waiting_times': [],
            'queue_lengths': [],
            'bed_utilization': [],
            'rejected_patients': 0,
            'total_patients': 0,
            'nigerian_metrics': {
                'insurance_distribution': {},
                'condition_distribution': {},
                'cost_breakdown': {},
                'transport_patterns': {},
                'seasonal_effects': {}
            }
        }
        
        # Ensure output directory exists
        Path('data/nigerian_simulations').mkdir(parents=True, exist_ok=True)
    
    def load_nigerian_parameters(self):
        """Load Nigerian-specific simulation parameters"""
        try:
            with open('data/processed/nigerian_simulation_params.json', 'r') as f:
                self.nigerian_params = json.load(f)
        except FileNotFoundError:
            # Default Nigerian parameters if file not found
            self.nigerian_params = {
                'mean_inter_arrival_time': 45,  # minutes
                'acuity_distribution': {1: 0.1, 2: 0.2, 3: 0.3, 4: 0.3, 5: 0.1},
                'treatment_time_by_acuity': {1: 120, 2: 90, 3: 60, 4: 45, 5: 30},
                'waiting_time_by_acuity': {1: 15, 2: 45, 3: 120, 4: 180, 5: 240},
                'condition_prevalence': {
                    'malaria': 0.25,
                    'respiratory_infections': 0.18,
                    'trauma': 0.15,
                    'road_traffic_accidents': 0.15,
                    'hypertensive_crisis': 0.10
                }
            }
        
        # Nigerian hospital capacity adjustments
        if self.hospital_type == 'teaching_hospital':
            self.capacity_factor = 1.2
            self.staff_ratio = 1.0
        elif self.hospital_type == 'federal_medical_centre':
            self.capacity_factor = 1.0
            self.staff_ratio = 0.8
        else:
            self.capacity_factor = 0.8
            self.staff_ratio = 0.6
        
        # Location-specific factors
        location_factors = {
            'Lagos': 1.3,      # Higher demand
            'Kano': 1.2,
            'Rivers': 1.1,
            'Abuja': 1.1,
            'Others': 1.0
        }
        self.location_factor = location_factors.get(self.location, 1.0)
    
    def setup_simulation(self, env):
        """Setup simulation environment and resources"""
        self.env = env
        
        if self.strategy == 'optimized':
            # Nigerian optimized strategy - reserve beds for critical cases
            critical_ratio = 0.4  # 40% for critical cases (malaria, trauma, emergencies)
            self.critical_beds = simpy.Resource(env, capacity=max(1, int(self.num_beds * critical_ratio)))
            self.general_beds = simpy.Resource(env, capacity=self.num_beds - int(self.num_beds * critical_ratio))
        else:
            # FIFO - all beds in single pool
            self.beds = simpy.Resource(env, capacity=self.num_beds)
        
        # Nigerian-specific resources
        self.doctors = simpy.Resource(env, capacity=max(1, int(self.num_beds * 0.2 * self.staff_ratio)))
        self.nurses = simpy.Resource(env, capacity=max(1, int(self.num_beds * 0.8 * self.staff_ratio)))
        self.lab_services = simpy.Resource(env, capacity=max(1, int(self.num_beds * 0.1)))
    
    def patient_generator(self, env, arrival_params):
        """Generate Nigerian patients according to arrival patterns"""
        patient_id = 0
        
        while True:
            # Nigerian arrival pattern with location and capacity factors
            base_arrival_time = arrival_params.get('mean_inter_arrival', 45)
            adjusted_arrival_time = base_arrival_time / (self.location_factor * self.capacity_factor)
            
            # Generate inter-arrival time
            inter_arrival = np.random.exponential(adjusted_arrival_time)
            yield env.timeout(inter_arrival)
            
            # Generate Nigerian patient
            patient = self.generate_nigerian_patient(patient_id)
            patient_id += 1
            
            # Start patient process
            env.process(self.patient_process(env, patient))
    
    def generate_nigerian_patient(self, patient_id):
        """Generate a patient with Nigerian characteristics"""
        # Age distribution reflecting Nigerian demographics
        age = self.generate_nigerian_age()
        
        # Gender
        gender = np.random.choice(['Male', 'Female'], p=[0.51, 0.49])
        
        # Nigerian condition based on epidemiology
        condition = self.select_nigerian_condition(age, gender)
        
        # Acuity level based on condition and Nigerian context
        acuity = self.determine_acuity_level(condition, age)
        
        # Insurance status reflecting Nigerian reality
        insurance_status = np.random.choice(['NHIS', 'Private', 'Self-Pay'], p=[0.15, 0.10, 0.75])
        
        # Treatment parameters adjusted for Nigerian context
        treatment_time = self.calculate_nigerian_treatment_time(condition, acuity)
        
        # Nigerian-specific factors
        distance_km = np.random.exponential(15)  # Distance to hospital
        transport_mode = self.determine_transport_mode(distance_km)
        
        return {
            'id': patient_id,
            'arrival_time': self.env.now,
            'age': age,
            'gender': gender,
            'condition': condition,
            'acuity': acuity,
            'insurance_status': insurance_status,
            'treatment_time': treatment_time,
            'distance_km': distance_km,
            'transport_mode': transport_mode,
            'is_critical': self.is_critical_condition(condition, acuity),
            'wait_start': self.env.now,
            'treatment_start': None,
            'departure_time': None,
            'waiting_time': 0,
            'rejected': False,
            'cost_naira': 0
        }
    
    def generate_nigerian_age(self):
        """Generate age distribution reflecting Nigerian demographics"""
        # Nigeria has a young population
        if np.random.random() < 0.43:  # Under 18
            return np.random.randint(0, 18)
        elif np.random.random() < 0.35:  # 18-35
            return np.random.randint(18, 36)
        elif np.random.random() < 0.15:  # 36-50
            return np.random.randint(36, 51)
        else:  # Over 50
            return np.random.randint(51, 85)
    
    def select_nigerian_condition(self, age, gender):
        """Select condition based on Nigerian disease burden"""
        if age < 5:
            conditions = ['malaria', 'respiratory_infections', 'gastroenteritis', 'malnutrition']
            weights = [0.4, 0.3, 0.2, 0.1]
        elif age < 18:
            conditions = ['malaria', 'respiratory_infections', 'trauma', 'gastroenteritis']
            weights = [0.35, 0.25, 0.25, 0.15]
        elif age < 50:
            if gender == 'Female':
                conditions = ['malaria', 'hypertensive_crisis', 'road_traffic_accidents', 
                             'obstetric_emergencies', 'respiratory_infections']
                weights = [0.25, 0.15, 0.20, 0.15, 0.25]
            else:
                conditions = ['road_traffic_accidents', 'malaria', 'trauma', 
                             'hypertensive_crisis', 'respiratory_infections']
                weights = [0.30, 0.25, 0.20, 0.10, 0.15]
        else:
            conditions = ['hypertensive_crisis', 'diabetes_complications', 'stroke', 
                         'heart_failure', 'respiratory_infections']
            weights = [0.30, 0.25, 0.20, 0.15, 0.10]
        
        return np.random.choice(conditions, p=weights)
    
    def determine_acuity_level(self, condition, age):
        """Determine acuity level based on Nigerian clinical priorities"""
        if condition in ['stroke', 'heart_failure', 'obstetric_emergencies']:
            acuity = np.random.choice([1, 2], p=[0.7, 0.3])
        elif condition in ['road_traffic_accidents', 'trauma', 'hypertensive_crisis']:
            acuity = np.random.choice([2, 3], p=[0.6, 0.4])
        elif condition == 'malaria':
            # Age-dependent malaria severity
            if age < 5:
                acuity = np.random.choice([2, 3, 4], p=[0.3, 0.4, 0.3])
            else:
                acuity = np.random.choice([3, 4, 5], p=[0.3, 0.5, 0.2])
        else:
            acuity = np.random.choice([3, 4, 5], p=[0.3, 0.5, 0.2])
        
        # Age adjustment for vulnerable populations
        if age < 2 or age > 70:
            acuity = max(1, acuity - 1)
        
        return acuity
    
    def is_critical_condition(self, condition, acuity):
        """Determine if condition is critical for Nigerian context"""
        critical_conditions = ['stroke', 'heart_failure', 'obstetric_emergencies', 
                              'road_traffic_accidents', 'trauma']
        return condition in critical_conditions or acuity <= 2
    
    def calculate_nigerian_treatment_time(self, condition, acuity):
        """Calculate treatment time considering Nigerian healthcare constraints"""
        base_times = {1: 150, 2: 120, 3: 90, 4: 60, 5: 45}  # Higher than international standards
        base_time = base_times[acuity]
        
        # Condition-specific adjustments
        condition_factors = {
            'malaria': 0.8,           # Well-established protocols
            'road_traffic_accidents': 1.5,  # Complex trauma
            'stroke': 1.3,            # Limited stroke units
            'respiratory_infections': 0.9,
            'hypertensive_crisis': 1.1,
            'obstetric_emergencies': 1.4
        }
        
        factor = condition_factors.get(condition, 1.0)
        
        # Hospital type adjustment
        if self.hospital_type != 'teaching_hospital':
            factor *= 1.2  # Less specialized care
        
        treatment_time = np.random.normal(base_time * factor, base_time * 0.3)
        return max(20, int(treatment_time))
    
    def determine_transport_mode(self, distance_km):
        """Determine transport mode based on Nigerian context"""
        if distance_km < 3:
            return np.random.choice(['Walking', 'Motorcycle', 'Car'], p=[0.3, 0.5, 0.2])
        elif distance_km < 15:
            return np.random.choice(['Motorcycle', 'Car', 'Bus'], p=[0.3, 0.5, 0.2])
        else:
            return np.random.choice(['Car', 'Bus'], p=[0.6, 0.4])
    
    def patient_process(self, env, patient):
        """Process a Nigerian patient through the ED"""
        self.results['total_patients'] += 1
        arrival_time = env.now
        
        # Determine bed allocation
        if self.strategy == 'optimized':
            if patient['is_critical']:
                # Critical patients try critical beds first
                if len(self.critical_beds.queue) + len(self.critical_beds.users) < self.critical_beds.capacity:
                    bed_resource = self.critical_beds
                elif len(self.general_beds.queue) + len(self.general_beds.users) < self.general_beds.capacity:
                    bed_resource = self.general_beds
                else:
                    # No beds available
                    patient['rejected'] = True
                    self.results['rejected_patients'] += 1
                    return
            else:
                # Non-critical patients use general beds
                if len(self.general_beds.queue) + len(self.general_beds.users) < self.general_beds.capacity:
                    bed_resource = self.general_beds
                else:
                    patient['rejected'] = True
                    self.results['rejected_patients'] += 1
                    return
        else:
            # FIFO strategy
            if len(self.beds.queue) + len(self.beds.users) < self.beds.capacity:
                bed_resource = self.beds
            else:
                patient['rejected'] = True
                self.results['rejected_patients'] += 1
                return
        
        # Request bed
        with bed_resource.request() as bed_req:
            yield bed_req
            
            # Calculate waiting time
            patient['waiting_time'] = env.now - arrival_time
            patient['treatment_start'] = env.now
            self.results['waiting_times'].append(patient['waiting_time'])
            
            # Nigerian healthcare resource allocation
            with self.doctors.request() as doctor_req, self.nurses.request() as nurse_req:
                yield doctor_req & nurse_req
                
                # Lab work for certain conditions
                if patient['condition'] in ['malaria', 'diabetes_complications']:
                    with self.lab_services.request() as lab_req:
                        yield lab_req
                        yield env.timeout(30)  # Lab processing time
                
                # Treatment process
                yield env.timeout(patient['treatment_time'])
        
        # Calculate costs in Naira
        patient['cost_naira'] = self.calculate_nigerian_cost(patient)
        
        # Patient outcome
        patient['outcome'] = self.determine_outcome(patient)
        patient['departure_time'] = env.now
        
        # Store patient data
        self.results['patients'].append(patient)
        
        # Update Nigerian-specific metrics
        self.update_nigerian_metrics(patient)
    
    def calculate_nigerian_cost(self, patient):
        """Calculate treatment costs in Nigerian Naira"""
        base_cost = 3000  # Basic consultation
        
        # Condition-specific costs
        condition_costs = {
            'malaria': 8000,
            'road_traffic_accidents': 45000,
            'stroke': 75000,
            'hypertensive_crisis': 20000,
            'respiratory_infections': 10000,
            'obstetric_emergencies': 35000,
            'trauma': 30000
        }
        
        condition_cost = condition_costs.get(patient['condition'], 12000)
        
        # Treatment time cost
        time_cost = patient['treatment_time'] * 40
        
        # Acuity level cost
        acuity_cost = (6 - patient['acuity']) * 5000
        
        total_cost = base_cost + condition_cost + time_cost + acuity_cost
        
        # Insurance adjustments
        if patient['insurance_status'] == 'NHIS':
            total_cost *= 0.2  # NHIS covers 80%
        elif patient['insurance_status'] == 'Private':
            total_cost *= 0.3  # Private covers 70%
        
        return int(total_cost)
    
    def determine_outcome(self, patient):
        """Determine patient outcome based on Nigerian healthcare context"""
        if patient['acuity'] <= 2 and patient['waiting_time'] > 120:
            # Critical patients with long waits have worse outcomes
            return np.random.choice(['Improved', 'Stable', 'Transferred', 'Deteriorated'], 
                                  p=[0.5, 0.3, 0.15, 0.05])
        elif patient['acuity'] <= 3:
            return np.random.choice(['Improved', 'Stable', 'Transferred'], p=[0.7, 0.25, 0.05])
        else:
            return np.random.choice(['Improved', 'Stable'], p=[0.85, 0.15])
    
    def update_nigerian_metrics(self, patient):
        """Update Nigerian-specific metrics"""
        # Insurance distribution
        insurance = patient['insurance_status']
        self.results['nigerian_metrics']['insurance_distribution'][insurance] = \
            self.results['nigerian_metrics']['insurance_distribution'].get(insurance, 0) + 1
        
        # Condition distribution
        condition = patient['condition']
        self.results['nigerian_metrics']['condition_distribution'][condition] = \
            self.results['nigerian_metrics']['condition_distribution'].get(condition, 0) + 1
        
        # Transport patterns
        transport = patient['transport_mode']
        self.results['nigerian_metrics']['transport_patterns'][transport] = \
            self.results['nigerian_metrics']['transport_patterns'].get(transport, 0) + 1
    
    def run_simulation(self, arrival_params):
        """Run the complete Nigerian emergency department simulation"""
        print(f"🇳🇬 Running Nigerian {self.strategy.upper()} simulation...")
        print(f"   Hospital: {self.hospital_type} in {self.location}")
        print(f"   Beds: {self.num_beds}, Duration: {self.simulation_time/60:.1f} hours")
        
        # Create environment
        env = simpy.Environment()
        
        # Setup resources
        self.setup_simulation(env)
        
        # Start patient arrival process
        env.process(self.patient_generator(env, arrival_params))
        
        # Monitor bed utilization
        env.process(self.monitor_bed_utilization(env))
        
        # Run simulation
        env.run(until=self.simulation_time)
        
        # Calculate final statistics
        self.calculate_nigerian_statistics()
        
        return self.results
    
    def monitor_bed_utilization(self, env):
        """Monitor bed utilization throughout simulation"""
        while True:
            if self.strategy == 'optimized':
                critical_utilization = (self.critical_beds.capacity - len(self.critical_beds.queue)) / self.critical_beds.capacity
                general_utilization = (self.general_beds.capacity - len(self.general_beds.queue)) / self.general_beds.capacity
                total_utilization = (critical_utilization + general_utilization) / 2
            else:
                total_utilization = (self.beds.capacity - len(self.beds.queue)) / self.beds.capacity
            
            self.results['bed_utilization'].append(total_utilization)
            yield env.timeout(60)  # Check every hour
    
    def calculate_nigerian_statistics(self):
        """Calculate Nigerian emergency department statistics"""
        if self.results['patients']:
            total_patients = len(self.results['patients'])
            
            # Basic metrics
            avg_waiting_time = np.mean([p['waiting_time'] for p in self.results['patients']])
            avg_treatment_time = np.mean([p['treatment_time'] for p in self.results['patients']])
            avg_cost = np.mean([p['cost_naira'] for p in self.results['patients']])
            
            # Nigerian-specific metrics
            self_pay_patients = sum(1 for p in self.results['patients'] if p['insurance_status'] == 'Self-Pay')
            malaria_cases = sum(1 for p in self.results['patients'] if p['condition'] == 'malaria')
            critical_cases = sum(1 for p in self.results['patients'] if p['acuity'] <= 2)
            
            # Update results
            self.results.update({
                'avg_waiting_time': avg_waiting_time,
                'avg_treatment_time': avg_treatment_time,
                'avg_cost_naira': avg_cost,
                'total_patients_treated': total_patients,
                'rejection_rate': self.results['rejected_patients'] / self.results['total_patients'],
                'self_pay_percentage': self_pay_patients / total_patients,
                'malaria_percentage': malaria_cases / total_patients,
                'critical_cases_percentage': critical_cases / total_patients,
                'avg_bed_utilization': np.mean(self.results['bed_utilization']) if self.results['bed_utilization'] else 0
            })
        
        print(f"   ✅ Processed {len(self.results['patients'])} patients")
        print(f"   📊 Avg waiting time: {self.results.get('avg_waiting_time', 0):.1f} minutes")
        print(f"   💰 Avg cost: ₦{self.results.get('avg_cost_naira', 0):,.0f}")

def main():
    """Main function to run Nigerian emergency department simulation"""
    print("🇳🇬 Nigerian Emergency Department Simulation")
    print("=" * 50)
    
    # Load Nigerian arrival parameters
    try:
        with open('data/processed/nigerian_simulation_params.json', 'r') as f:
            arrival_params = json.load(f)
    except FileNotFoundError:
        arrival_params = {'mean_inter_arrival': 45}
    
    # Nigerian hospital scenarios
    nigerian_scenarios = [
        {
            'name': 'Lagos Teaching Hospital',
            'beds': 40,
            'hospital_type': 'teaching_hospital',
            'location': 'Lagos'
        },
        {
            'name': 'Kano State Hospital',
            'beds': 25,
            'hospital_type': 'state_hospital',
            'location': 'Kano'
        },
        {
            'name': 'Abuja Federal Medical Centre',
            'beds': 30,
            'hospital_type': 'federal_medical_centre',
            'location': 'Abuja'
        }
    ]
    
    all_results = {}
    
    for scenario in nigerian_scenarios:
        print(f"\n🏥 {scenario['name']} Simulation")
        print("-" * 40)
        
        scenario_results = {}
        
        for strategy in ['fifo', 'optimized']:
            print(f"\n📊 Running {strategy.upper()} strategy...")
            
            sim = NigerianEmergencyDepartmentSimulation(
                num_beds=scenario['beds'],
                simulation_time=24*60,  # 24 hours
                strategy=strategy,
                hospital_type=scenario['hospital_type'],
                location=scenario['location']
            )
            
            results = sim.run_simulation(arrival_params)
            scenario_results[strategy] = results
        
        all_results[scenario['name']] = scenario_results
        
        # Print comparison
        fifo_results = scenario_results['fifo']
        opt_results = scenario_results['optimized']
        
        print(f"\n📋 {scenario['name']} Results Summary:")
        print(f"   FIFO: {len(fifo_results['patients'])} patients, {fifo_results.get('avg_waiting_time', 0):.1f}min wait")
        print(f"   OPT:  {len(opt_results['patients'])} patients, {opt_results.get('avg_waiting_time', 0):.1f}min wait")
    
    # Save results
    output_file = 'data/nigerian_simulations/nigerian_simulation_results.json'
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print(f"\n✅ Nigerian simulation results saved: {output_file}")
    print("\n🎯 Nigerian Emergency Department Optimization Analysis Complete!")

if __name__ == "__main__":
    main()
