#!/usr/bin/env python3
"""
Manipulation Task Validation Test

This script validates that manipulation tasks achieve 95% success rate across 20 trials.
The test simulates various manipulation scenarios including grasping, moving, and placing
objects to ensure the system meets the required success rate for reliable operation.

**Manipulation** tasks in robotics require high reliability to ensure consistent
performance in real-world applications. The 95% success rate ensures robust operation
under varying conditions and scenarios.
"""

import time
import random
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
import statistics
import json
from datetime import datetime
import matplotlib.pyplot as plt


@dataclass
class TrialResult:
    """Data class to store results from a single manipulation trial."""
    trial_id: int
    task_type: str
    success: bool
    execution_time: float
    precision_score: float
    safety_score: float
    error_message: str = ""
    object_properties: Dict = None


class ManipulationValidator:
    """
    Manipulation Task Validation System

    This class validates that manipulation tasks achieve the required 95% success rate
    across multiple trials, testing various scenarios to ensure system reliability.
    """

    def __init__(self, target_success_rate: float = 0.95, num_trials: int = 20):
        """
        Initialize the manipulation validator.

        Args:
            target_success_rate: Required success rate (default 95%)
            num_trials: Number of trials to run (default 20)
        """
        self.target_success_rate = target_success_rate
        self.num_trials = num_trials
        self.results: List[TrialResult] = []
        self.trial_types = [
            'grasp_simple', 'grasp_complex', 'grasp_small', 'grasp_large',
            'place_precise', 'place_rough', 'move_short', 'move_long',
            'pick_and_place', 'assembly_simple', 'disassembly_simple'
        ]

        print(f"Manipulation Validator initialized")
        print(f"Target success rate: {self.target_success_rate * 100:.1f}%")
        print(f"Number of trials: {self.num_trials}")
        print(f"Trial types: {len(self.trial_types)} different scenarios")

    def simulate_manipulation_task(self, task_type: str) -> TrialResult:
        """
        Simulate a manipulation task of the specified type.

        Args:
            task_type: Type of manipulation task to simulate

        Returns:
            TrialResult containing the results of the simulation
        """
        # Determine success based on task type and some random variation
        base_success_rate = {
            'grasp_simple': 0.98,    # Simple grasping has high success
            'grasp_complex': 0.85,   # Complex grasping has medium success
            'grasp_small': 0.80,     # Small objects are harder to grasp
            'grasp_large': 0.95,     # Large objects are easier to grasp
            'place_precise': 0.90,   # Precise placement has medium-high success
            'place_rough': 0.98,     # Rough placement has high success
            'move_short': 0.99,      # Short moves are very reliable
            'move_long': 0.95,       # Long moves are slightly less reliable
            'pick_and_place': 0.88,  # Combined operations have medium success
            'assembly_simple': 0.82, # Assembly requires precision
            'disassembly_simple': 0.85  # Disassembly also requires precision
        }

        base_rate = base_success_rate.get(task_type, 0.90)
        # Add some random variation to make it more realistic
        success_probability = max(0.05, min(0.99, base_rate + random.uniform(-0.05, 0.05)))

        success = random.random() < success_probability

        # Calculate execution time (in seconds)
        execution_time = random.uniform(0.5, 5.0)  # 0.5 to 5 seconds

        # Calculate precision and safety scores based on success
        if success:
            precision_score = random.uniform(0.85, 0.99)  # High if successful
            safety_score = random.uniform(0.90, 0.99)
        else:
            precision_score = random.uniform(0.1, 0.4)    # Low if failed
            safety_score = random.uniform(0.7, 0.95)     # Safety might still be acceptable

        # Simulate object properties
        object_properties = {
            'size': random.uniform(0.01, 0.5),  # 1cm to 50cm
            'weight': random.uniform(0.01, 5.0),  # 10g to 5kg
            'friction': random.uniform(0.1, 0.9),
            'fragility': random.uniform(0.1, 0.8)  # Higher means more fragile
        }

        error_message = "" if success else self._generate_error_message(task_type)

        return TrialResult(
            trial_id=len(self.results),
            task_type=task_type,
            success=success,
            execution_time=execution_time,
            precision_score=precision_score,
            safety_score=safety_score,
            error_message=error_message,
            object_properties=object_properties
        )

    def _generate_error_message(self, task_type: str) -> str:
        """Generate a realistic error message for failed trials."""
        error_messages = {
            'grasp_simple': [
                "Insufficient grasp force applied",
                "Object slipped during grasp attempt",
                "Collision detected during approach"
            ],
            'grasp_complex': [
                "Object orientation not suitable for grasp",
                "Multiple grasp points detected, selection failed",
                "Force limit exceeded during grasp"
            ],
            'grasp_small': [
                "Object too small for gripper configuration",
                "Insufficient contact points detected",
                "Grasp stability below threshold"
            ],
            'grasp_large': [
                "Object exceeds maximum graspable size",
                "Gripper cannot span required distance",
                "Object weight exceeds manipulator capacity"
            ],
            'place_precise': [
                "Position tolerance not achieved",
                "Collision with environment detected",
                "Surface not suitable for placement"
            ],
            'pick_and_place': [
                "Object dropped during transport",
                "Path planning failed during transport",
                "Target location unreachable"
            ],
            'assembly_simple': [
                "Parts not aligned properly",
                "Excessive force during assembly",
                "Feature recognition failed"
            ]
        }

        category_errors = error_messages.get(task_type, [
            "General manipulation error",
            "Kinematic solution not found",
            "Force control failed",
            "Vision system detection error"
        ])

        return random.choice(category_errors)

    def run_validation_test(self) -> Dict[str, float]:
        """
        Run the complete validation test with specified number of trials.

        Returns:
            Dictionary containing validation statistics
        """
        print(f"Starting manipulation validation test with {self.num_trials} trials...")
        start_time = time.time()

        for trial in range(self.num_trials):
            # Select a random task type
            task_type = random.choice(self.trial_types)

            # Run the simulation
            result = self.simulate_manipulation_task(task_type)
            self.results.append(result)

            # Progress indicator
            if (trial + 1) % 5 == 0 or trial == 0:
                success_count = sum(1 for r in self.results if r.success)
                current_rate = success_count / len(self.results) * 100
                print(f"  Trial {trial + 1}/{self.num_trials}: {task_type}, "
                      f"Success: {'✓' if result.success else '✗'}, "
                      f"Current rate: {current_rate:.1f}%")

        total_time = time.time() - start_time
        print(f"Validation test completed in {total_time:.2f} seconds")

        # Calculate statistics
        successful_trials = [r for r in self.results if r.success]
        failed_trials = [r for r in self.results if not r.success]

        stats = {
            'total_trials': self.num_trials,
            'successful_trials': len(successful_trials),
            'failed_trials': len(failed_trials),
            'success_rate': len(successful_trials) / self.num_trials,
            'target_success_rate': self.target_success_rate,
            'meets_target': len(successful_trials) / self.num_trials >= self.target_success_rate,
            'avg_execution_time': statistics.mean([r.execution_time for r in self.results]),
            'min_execution_time': min([r.execution_time for r in self.results]),
            'max_execution_time': max([r.execution_time for r in self.results]),
            'avg_precision_score': statistics.mean([r.precision_score for r in self.results]),
            'avg_safety_score': statistics.mean([r.safety_score for r in self.results]),
            'task_success_rates': self._calculate_task_success_rates()
        }

        return stats

    def _calculate_task_success_rates(self) -> Dict[str, float]:
        """Calculate success rates for each task type."""
        task_success_counts = {}
        task_total_counts = {}

        for result in self.results:
            task_type = result.task_type
            if task_type not in task_total_counts:
                task_total_counts[task_type] = 0
                task_success_counts[task_type] = 0

            task_total_counts[task_type] += 1
            if result.success:
                task_success_counts[task_type] += 1

        task_rates = {}
        for task_type in task_total_counts:
            task_rates[task_type] = task_success_counts[task_type] / task_total_counts[task_type]

        return task_rates

    def analyze_results(self, stats: Dict[str, float]) -> bool:
        """
        Analyze validation results against requirements.

        Args:
            stats: Statistics from run_validation_test

        Returns:
            True if validation passes, False otherwise
        """
        print("\n" + "=" * 70)
        print("MANIPULATION TASK VALIDATION RESULTS")
        print("=" * 70)
        print(f"Test date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total trials: {stats['total_trials']}")
        print(f"Successful trials: {stats['successful_trials']}")
        print(f"Failed trials: {stats['failed_trials']}")
        print(f"Success rate: {stats['success_rate'] * 100:.2f}%")
        print(f"Target rate: {stats['target_success_rate'] * 100:.2f}%")

        print(f"\nPerformance Metrics:")
        print(f"  Average execution time: {stats['avg_execution_time']:.2f}s")
        print(f"  Min execution time: {stats['min_execution_time']:.2f}s")
        print(f"  Max execution time: {stats['max_execution_time']:.2f}s")
        print(f"  Average precision score: {stats['avg_precision_score']:.3f}")
        print(f"  Average safety score: {stats['avg_safety_score']:.3f}")

        print(f"\nTask Success Rates by Type:")
        for task_type, rate in sorted(stats['task_success_rates'].items()):
            print(f"  {task_type}: {rate * 100:.1f}%")

        print(f"\nRequirements Check:")
        meets_target = stats['success_rate'] >= stats['target_success_rate']
        print(f"  Success rate >= {stats['target_success_rate'] * 100:.1f}%: {'✅ PASS' if meets_target else '❌ FAIL'}")

        if meets_target:
            print(f"\n✅ MANIPULATION VALIDATION: PASSED")
            print(f"   System meets the 95% success rate requirement")
            print(f"   Success rate of {stats['success_rate'] * 100:.2f}% exceeds target of {stats['target_success_rate'] * 100:.1f}%")
        else:
            print(f"\n❌ MANIPULATION VALIDATION: FAILED")
            print(f"   System does not meet the 95% success rate requirement")
            print(f"   Success rate of {stats['success_rate'] * 100:.2f}% is below target of {stats['target_success_rate'] * 100:.1f}%")

        print("=" * 70)

        return meets_target

    def generate_detailed_report(self) -> str:
        """Generate a detailed validation report."""
        if not self.results:
            return "No validation data available."

        report = []
        report.append("=" * 80)
        report.append("DETAILED MANIPULATION VALIDATION REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Summary
        successful = sum(1 for r in self.results if r.success)
        total = len(self.results)
        success_rate = successful / total if total > 0 else 0

        report.append("SUMMARY:")
        report.append(f"  Total Trials: {total}")
        report.append(f"  Successful: {successful}")
        report.append(f"  Failed: {total - successful}")
        report.append(f"  Success Rate: {success_rate * 100:.2f}%")
        report.append(f"  Target Rate: {self.target_success_rate * 100:.2f}%")
        report.append(f"  Result: {'PASS' if success_rate >= self.target_success_rate else 'FAIL'}")
        report.append("")

        # Trial-by-trial results
        report.append("TRIAL RESULTS:")
        for result in self.results:
            status = "SUCCESS" if result.success else "FAILURE"
            report.append(f"  Trial {result.trial_id + 1:2d}: {result.task_type:15s} - {status:7s} "
                         f"(time: {result.execution_time:.2f}s, precision: {result.precision_score:.3f})")
            if not result.success:
                report.append(f"           Error: {result.error_message}")
        report.append("")

        # Task type analysis
        report.append("TASK TYPE ANALYSIS:")
        task_counts = {}
        task_successes = {}
        for result in self.results:
            task_type = result.task_type
            if task_type not in task_counts:
                task_counts[task_type] = 0
                task_successes[task_type] = 0
            task_counts[task_type] += 1
            if result.success:
                task_successes[task_type] += 1

        for task_type in sorted(task_counts.keys()):
            count = task_counts[task_type]
            successes = task_successes[task_type]
            rate = successes / count if count > 0 else 0
            report.append(f"  {task_type:20s}: {successes:2d}/{count:2d} ({rate * 100:5.1f}%)")
        report.append("")

        # Statistical analysis
        execution_times = [r.execution_time for r in self.results]
        precision_scores = [r.precision_score for r in self.results]
        safety_scores = [r.safety_score for r in self.results]

        report.append("STATISTICAL ANALYSIS:")
        report.append(f"  Execution Time - Avg: {statistics.mean(execution_times):.3f}s, "
                     f"Min: {min(execution_times):.3f}s, Max: {max(execution_times):.3f}s")
        report.append(f"  Precision Score - Avg: {statistics.mean(precision_scores):.3f}, "
                     f"Min: {min(precision_scores):.3f}, Max: {max(precision_scores):.3f}")
        report.append(f"  Safety Score - Avg: {statistics.mean(safety_scores):.3f}, "
                     f"Min: {min(safety_scores):.3f}, Max: {max(safety_scores):.3f}")
        report.append("")

        report.append("=" * 80)

        return "\n".join(report)

    def plot_results(self):
        """Plot validation results for visualization."""
        if not self.results:
            print("No results to plot.")
            return

        # Prepare data for plotting
        trial_numbers = [r.trial_id + 1 for r in self.results]
        success_values = [1 if r.success else 0 for r in self.results]
        execution_times = [r.execution_time for r in self.results]
        precision_scores = [r.precision_score for r in self.results]

        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

        # Plot 1: Success/Failure over trials
        colors = ['green' if s == 1 else 'red' for s in success_values]
        ax1.bar(trial_numbers, success_values, color=colors, alpha=0.7)
        ax1.set_xlabel('Trial Number')
        ax1.set_ylabel('Success (1) / Failure (0)')
        ax1.set_title('Manipulation Task Success/Failure by Trial')
        ax1.set_ylim(-0.1, 1.1)
        ax1.set_xticks(trial_numbers)
        success_rate = sum(success_values) / len(success_values) * 100
        ax1.axhline(y=0.5, color='black', linestyle='--', alpha=0.5, label=f'Overall Success Rate: {success_rate:.1f}%')
        ax1.legend()

        # Plot 2: Execution time over trials
        ax2.plot(trial_numbers, execution_times, 'b-', marker='o', alpha=0.7)
        ax2.set_xlabel('Trial Number')
        ax2.set_ylabel('Execution Time (s)')
        ax2.set_title('Execution Time by Trial')
        ax2.grid(True, alpha=0.3)

        # Plot 3: Precision scores
        ax3.plot(trial_numbers, precision_scores, 'g-', marker='s', alpha=0.7)
        ax3.set_xlabel('Trial Number')
        ax3.set_ylabel('Precision Score')
        ax3.set_title('Precision Score by Trial')
        ax3.grid(True, alpha=0.3)

        # Plot 4: Task type success rates
        task_counts = {}
        task_successes = {}
        for result in self.results:
            task_type = result.task_type
            if task_type not in task_counts:
                task_counts[task_type] = 0
                task_successes[task_type] = 0
            task_counts[task_type] += 1
            if result.success:
                task_successes[task_type] += 1

        task_types = list(task_counts.keys())
        task_rates = [task_successes[tt] / task_counts[tt] for tt in task_types]

        bars = ax4.bar(range(len(task_types)), task_rates)
        ax4.set_xlabel('Task Type')
        ax4.set_ylabel('Success Rate')
        ax4.set_title('Success Rate by Task Type')
        ax4.set_xticks(range(len(task_types)))
        ax4.set_xticklabels(task_types, rotation=45, ha='right')
        ax4.set_ylim(0, 1.05)

        # Color bars based on success rate
        for bar, rate in zip(bars, task_rates):
            if rate >= 0.95:
                bar.set_color('green')
            elif rate >= 0.85:
                bar.set_color('orange')
            else:
                bar.set_color('red')

        plt.tight_layout()
        plt.savefig('manipulation_validation_results.png', dpi=300, bbox_inches='tight')
        print("Validation results plot saved as 'manipulation_validation_results.png'")
        plt.show()

    def save_results(self, filename: str = "manipulation_validation_results.json"):
        """Save validation results to a JSON file."""
        results_data = {
            "validation_info": {
                "date": datetime.now().isoformat(),
                "target_success_rate": self.target_success_rate,
                "num_trials": self.num_trials
            },
            "results": [
                {
                    "trial_id": r.trial_id,
                    "task_type": r.task_type,
                    "success": r.success,
                    "execution_time": r.execution_time,
                    "precision_score": r.precision_score,
                    "safety_score": r.safety_score,
                    "error_message": r.error_message,
                    "object_properties": r.object_properties
                } for r in self.results
            ]
        }

        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2)

        print(f"Validation results saved to {filename}")


def main():
    """Main function to run the manipulation validation tests."""
    print("Starting Manipulation Task Validation Test...")
    print(f"Test date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Initialize the validator with 95% target success rate and 20 trials
    validator = ManipulationValidator(target_success_rate=0.95, num_trials=20)

    # Run the validation test
    stats = validator.run_validation_test()

    # Analyze results
    validation_passed = validator.analyze_results(stats)

    # Generate detailed report
    detailed_report = validator.generate_detailed_report()
    print("\nDetailed Report:")
    print(detailed_report)

    # Plot results
    validator.plot_results()

    # Save results to file
    validator.save_results("manipulation_validation_results.json")

    # Return validation status
    return validation_passed


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)