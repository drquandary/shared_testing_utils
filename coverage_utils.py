"""
Coverage reporting and analysis utilities for BSC AI Applications.

Provides tools for generating coverage reports, analyzing coverage gaps,
and ensuring coverage standards are met across all applications.
"""

import os
import json
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass
import xml.etree.ElementTree as ET


@dataclass
class CoverageResults:
    """Container for coverage analysis results."""
    total_coverage: float
    file_coverage: Dict[str, float]
    missing_lines: Dict[str, List[int]]
    uncovered_functions: List[str]
    branch_coverage: Optional[float] = None
    total_lines: int = 0
    covered_lines: int = 0
    
    @property
    def coverage_grade(self) -> str:
        """Get letter grade for coverage percentage."""
        if self.total_coverage >= 95:
            return 'A+'
        elif self.total_coverage >= 90:
            return 'A'
        elif self.total_coverage >= 85:
            return 'B+'
        elif self.total_coverage >= 80:
            return 'B'
        elif self.total_coverage >= 75:
            return 'C+'
        elif self.total_coverage >= 70:
            return 'C'
        elif self.total_coverage >= 65:
            return 'D'
        else:
            return 'F'


class CoverageReporter:
    """Generate and analyze coverage reports."""
    
    def __init__(self, project_path: Path):
        self.project_path = Path(project_path)
        self.coverage_file = self.project_path / '.coverage'
        self.reports_dir = self.project_path / 'coverage_reports'
        self.reports_dir.mkdir(exist_ok=True)
    
    def run_coverage(self, test_path: str = 'tests', source_path: str = 'app') -> CoverageResults:
        """Run coverage analysis and return results."""
        try:
            # Change to project directory
            original_cwd = os.getcwd()
            os.chdir(self.project_path)
            
            # Run pytest with coverage
            cmd = [
                'python', '-m', 'pytest',
                '--cov=' + source_path,
                '--cov-report=term-missing',
                '--cov-report=xml:coverage_reports/coverage.xml',
                '--cov-report=html:coverage_reports/html',
                '--cov-report=json:coverage_reports/coverage.json',
                test_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Warning: Tests failed or had issues: {result.stderr}")
            
            # Parse coverage results
            return self._parse_coverage_results()
            
        except Exception as e:
            print(f"Error running coverage: {e}")
            return CoverageResults(
                total_coverage=0.0,
                file_coverage={},
                missing_lines={},
                uncovered_functions=[],
                total_lines=0,
                covered_lines=0
            )
        finally:
            os.chdir(original_cwd)
    
    def _parse_coverage_results(self) -> CoverageResults:
        """Parse coverage results from generated files."""
        json_file = self.reports_dir / 'coverage.json'
        xml_file = self.reports_dir / 'coverage.xml'
        
        # Try to parse JSON report first
        if json_file.exists():
            return self._parse_json_coverage(json_file)
        elif xml_file.exists():
            return self._parse_xml_coverage(xml_file)
        else:
            print("No coverage reports found")
            return CoverageResults(
                total_coverage=0.0,
                file_coverage={},
                missing_lines={},
                uncovered_functions=[]
            )
    
    def _parse_json_coverage(self, json_file: Path) -> CoverageResults:
        """Parse JSON coverage report."""
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            total_coverage = data.get('totals', {}).get('percent_covered', 0.0)
            total_lines = data.get('totals', {}).get('num_statements', 0)
            covered_lines = data.get('totals', {}).get('covered_lines', 0)
            
            file_coverage = {}
            missing_lines = {}
            
            for filepath, file_data in data.get('files', {}).items():
                file_coverage[filepath] = file_data.get('summary', {}).get('percent_covered', 0.0)
                missing_lines[filepath] = file_data.get('missing_lines', [])
            
            return CoverageResults(
                total_coverage=total_coverage,
                file_coverage=file_coverage,
                missing_lines=missing_lines,
                uncovered_functions=[],  # Not available in JSON format
                total_lines=total_lines,
                covered_lines=covered_lines
            )
            
        except Exception as e:
            print(f"Error parsing JSON coverage: {e}")
            return CoverageResults(0.0, {}, {}, [])
    
    def _parse_xml_coverage(self, xml_file: Path) -> CoverageResults:
        """Parse XML coverage report."""
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Get overall coverage
            total_coverage = 0.0
            total_lines = 0
            covered_lines = 0
            
            for coverage_elem in root.iter('coverage'):
                total_coverage = float(coverage_elem.get('line-rate', 0)) * 100
                break
            
            file_coverage = {}
            missing_lines = {}
            
            # Parse file-level coverage
            for class_elem in root.iter('class'):
                filename = class_elem.get('filename', '')
                line_rate = float(class_elem.get('line-rate', 0)) * 100
                file_coverage[filename] = line_rate
                
                # Get missing lines
                missing = []
                for line_elem in class_elem.iter('line'):
                    if int(line_elem.get('hits', 0)) == 0:
                        missing.append(int(line_elem.get('number', 0)))
                missing_lines[filename] = missing
            
            return CoverageResults(
                total_coverage=total_coverage,
                file_coverage=file_coverage,
                missing_lines=missing_lines,
                uncovered_functions=[],
                total_lines=total_lines,
                covered_lines=covered_lines
            )
            
        except Exception as e:
            print(f"Error parsing XML coverage: {e}")
            return CoverageResults(0.0, {}, {}, [])
    
    def generate_coverage_report(self, results: CoverageResults) -> str:
        """Generate a formatted coverage report."""
        report = f"""
Coverage Report
===============

Overall Coverage: {results.total_coverage:.2f}% ({results.coverage_grade})
Total Lines: {results.total_lines}
Covered Lines: {results.covered_lines}
Missing Lines: {results.total_lines - results.covered_lines}

File-by-File Coverage:
----------------------
"""
        
        # Sort files by coverage percentage
        sorted_files = sorted(results.file_coverage.items(), key=lambda x: x[1])
        
        for filepath, coverage in sorted_files:
            missing_count = len(results.missing_lines.get(filepath, []))
            report += f"{filepath}: {coverage:.2f}% ({missing_count} missing lines)\n"
        
        # Add recommendations
        report += "\nRecommendations:\n"
        report += "================\n"
        
        if results.total_coverage < 80:
            report += "⚠️  Coverage is below minimum threshold (80%)\n"
        
        low_coverage_files = [f for f, c in results.file_coverage.items() if c < 70]
        if low_coverage_files:
            report += f"📝 Files needing attention: {', '.join(low_coverage_files)}\n"
        
        if results.total_coverage >= 90:
            report += "✅ Excellent coverage! Consider aiming for 95%+\n"
        elif results.total_coverage >= 80:
            report += "✅ Good coverage! Aim to reach 90%+\n"
        
        return report
    
    def save_report(self, results: CoverageResults, filename: str = 'coverage_summary.txt'):
        """Save coverage report to file."""
        report = self.generate_coverage_report(results)
        report_file = self.reports_dir / filename
        
        with open(report_file, 'w') as f:
            f.write(report)
        
        return report_file
    
    def check_coverage_requirements(self, results: CoverageResults, 
                                  minimum_coverage: float = 80.0) -> Dict[str, Any]:
        """Check if coverage meets requirements."""
        return {
            'meets_minimum': results.total_coverage >= minimum_coverage,
            'total_coverage': results.total_coverage,
            'minimum_required': minimum_coverage,
            'gap': max(0, minimum_coverage - results.total_coverage),
            'grade': results.coverage_grade,
            'files_below_threshold': [
                filepath for filepath, coverage in results.file_coverage.items()
                if coverage < minimum_coverage
            ]
        }


class CoverageAnalyzer:
    """Analyze coverage patterns and provide recommendations."""
    
    def __init__(self, project_path: Path):
        self.project_path = Path(project_path)
    
    def analyze_coverage_trends(self, historical_results: List[CoverageResults]) -> Dict[str, Any]:
        """Analyze coverage trends over time."""
        if len(historical_results) < 2:
            return {'error': 'Need at least 2 coverage results for trend analysis'}
        
        coverages = [r.total_coverage for r in historical_results]
        
        # Calculate trend
        trend = 'improving' if coverages[-1] > coverages[0] else 'declining'
        if abs(coverages[-1] - coverages[0]) < 1.0:
            trend = 'stable'
        
        return {
            'trend': trend,
            'current_coverage': coverages[-1],
            'previous_coverage': coverages[-2],
            'change': coverages[-1] - coverages[-2],
            'best_coverage': max(coverages),
            'worst_coverage': min(coverages),
            'average_coverage': sum(coverages) / len(coverages)
        }
    
    def identify_coverage_gaps(self, results: CoverageResults) -> Dict[str, Any]:
        """Identify the most critical coverage gaps."""
        gaps = []
        
        # Find files with low coverage and many missing lines
        for filepath, coverage in results.file_coverage.items():
            missing_lines = len(results.missing_lines.get(filepath, []))
            if coverage < 80 and missing_lines > 10:
                gaps.append({
                    'file': filepath,
                    'coverage': coverage,
                    'missing_lines': missing_lines,
                    'priority': 'high' if coverage < 50 else 'medium'
                })
        
        # Sort by priority and coverage
        gaps.sort(key=lambda x: (x['priority'] == 'high', -x['coverage'], -x['missing_lines']))
        
        return {
            'critical_gaps': gaps[:5],  # Top 5 critical gaps
            'total_files_below_80': len([f for f, c in results.file_coverage.items() if c < 80]),
            'average_missing_lines': sum(len(lines) for lines in results.missing_lines.values()) / len(results.missing_lines) if results.missing_lines else 0
        }
    
    def suggest_test_improvements(self, results: CoverageResults) -> List[str]:
        """Suggest specific improvements to increase coverage."""
        suggestions = []
        
        if results.total_coverage < 60:
            suggestions.append("Add basic unit tests for all major functions and classes")
            suggestions.append("Focus on testing the main application logic first")
        
        elif results.total_coverage < 80:
            suggestions.append("Add edge case tests for existing functions")
            suggestions.append("Test error handling and exception paths")
            suggestions.append("Add integration tests for component interactions")
        
        elif results.total_coverage < 90:
            suggestions.append("Test all conditional branches and loops")
            suggestions.append("Add tests for configuration and utility functions")
            suggestions.append("Test all API endpoints with various inputs")
        
        else:
            suggestions.append("Focus on branch coverage and complex scenarios")
            suggestions.append("Add property-based testing for robust validation")
            suggestions.append("Test performance and concurrency edge cases")
        
        # File-specific suggestions
        low_coverage_files = [f for f, c in results.file_coverage.items() if c < 70]
        if low_coverage_files:
            suggestions.append(f"Priority files to test: {', '.join(low_coverage_files[:3])}")
        
        return suggestions


def run_multi_app_coverage(apps_directory: Path, minimum_coverage: float = 80.0) -> Dict[str, Any]:
    """Run coverage analysis across multiple applications."""
    results = {}
    
    # Find all applications (directories with app/ and tests/ subdirectories)
    for app_dir in apps_directory.iterdir():
        if not app_dir.is_dir():
            continue
        
        app_path = app_dir / 'app'
        tests_path = app_dir / 'tests'
        
        if not (app_path.exists() and tests_path.exists()):
            continue
        
        print(f"Running coverage for {app_dir.name}...")
        
        reporter = CoverageReporter(app_dir)
        coverage_results = reporter.run_coverage()
        requirements_check = reporter.check_coverage_requirements(coverage_results, minimum_coverage)
        
        results[app_dir.name] = {
            'coverage_results': coverage_results,
            'requirements_check': requirements_check,
            'report_path': reporter.save_report(coverage_results)
        }
    
    # Generate summary report
    summary_report = generate_multi_app_summary(results, minimum_coverage)
    
    return {
        'individual_results': results,
        'summary': summary_report
    }


def generate_multi_app_summary(results: Dict[str, Any], minimum_coverage: float) -> Dict[str, Any]:
    """Generate summary report for multiple applications."""
    total_apps = len(results)
    apps_meeting_requirements = sum(1 for r in results.values() if r['requirements_check']['meets_minimum'])
    
    coverage_scores = [r['coverage_results'].total_coverage for r in results.values()]
    
    return {
        'total_applications': total_apps,
        'apps_meeting_requirements': apps_meeting_requirements,
        'compliance_rate': (apps_meeting_requirements / total_apps) * 100 if total_apps > 0 else 0,
        'average_coverage': sum(coverage_scores) / len(coverage_scores) if coverage_scores else 0,
        'best_coverage': max(coverage_scores) if coverage_scores else 0,
        'worst_coverage': min(coverage_scores) if coverage_scores else 0,
        'apps_needing_improvement': [
            name for name, data in results.items()
            if not data['requirements_check']['meets_minimum']
        ]
    }