"""
Main orchestrator for the Auto-Submission Readiness Agent.
Coordinates rubric parsing, project scanning, evidence matching, and report generation.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

from .rubric_parser import RubricParser
from .project_scanner import ProjectScanner
from .evidence_matcher import EvidenceMatcher
from .report_generator import ReportGenerator


class SubmissionAgent:
    """Main agent that orchestrates the submission readiness check."""
    
    def __init__(self, project_path: str, rubric_path: str, config_path: Optional[str] = None):
        """
        Initialize the submission agent.
        
        Args:
            project_path: Path to the project folder to analyze
            rubric_path: Path to the rubric file (PDF or text)
            config_path: Optional path to config.yaml for class-specific settings
        """
        self.project_path = Path(project_path)
        self.rubric_path = Path(rubric_path)
        self.config_path = Path(config_path) if config_path else None
        
        if not self.project_path.exists():
            raise ValueError(f"Project path does not exist: {project_path}")
        if not self.rubric_path.exists():
            raise ValueError(f"Rubric path does not exist: {rubric_path}")
        
        # Initialize components
        self.rubric_parser = RubricParser()
        self.project_scanner = ProjectScanner(self.project_path)
        self.evidence_matcher = EvidenceMatcher()
        self.report_generator = ReportGenerator()
        
        # Load config if provided
        self.config = self._load_config() if self.config_path else {}
    
    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        try:
            import yaml
        except ImportError:
            print("Warning: PyYAML not installed. Config file will be ignored.")
            return {}
        
        if self.config_path and self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def run(self) -> Dict:
        """
        Execute the full submission readiness check.
        
        Returns:
            Dictionary containing readiness status, score, and report path
        """
        print("Starting submission readiness check...")
        print(f"Project: {self.project_path}")
        print(f"Rubric: {self.rubric_path}\n")
        
        # Step 1: Parse rubric
        print("Step 1: Parsing rubric...")
        criteria = self.rubric_parser.parse(self.rubric_path)
        print(f"Found {len(criteria)} criteria\n")
        
        # Step 2: Scan project
        print("Step 2: Scanning project structure and content...")
        project_data = self.project_scanner.scan()
        print(f"Analyzed {len(project_data.get('files', []))} files\n")
        
        # Step 3: Match evidence
        print("Step 3: Matching rubric criteria with project evidence...")
        matches = self.evidence_matcher.match(criteria, project_data)
        print(f"Completed evidence matching\n")
        
        # Step 4: Calculate readiness score
        score = self._calculate_score(criteria, matches)
        is_ready = score >= 80.0
        
        # Step 5: Generate report
        print("Step 4: Generating submission report...")
        report_path = self.report_generator.generate(
            project_path=self.project_path,
            criteria=criteria,
            project_data=project_data,
            matches=matches,
            score=score,
            is_ready=is_ready
        )
        print(f"Report generated: {report_path}\n")
        
        # Final status
        status = "READY" if is_ready else "NOT READY"
        print("=" * 60)
        print(f"Submission Status: {status}")
        print(f"Readiness Score: {score:.1f}%")
        print("=" * 60)
        
        return {
            'status': status,
            'score': score,
            'is_ready': is_ready,
            'report_path': str(report_path),
            'criteria_count': len(criteria),
            'matches': matches
        }
    
    def _calculate_score(self, criteria: List[Dict], matches: List[Dict]) -> float:
        """
        Calculate overall readiness score based on criteria weights and matches.
        
        Args:
            criteria: List of rubric criteria with weights
            matches: List of match results from evidence matcher
            
        Returns:
            Overall score as percentage (0-100)
        """
        if not criteria:
            return 0.0
        
        total_weight = sum(c.get('weight', 1) for c in criteria)
        if total_weight == 0:
            total_weight = len(criteria)
        
        weighted_score = 0.0
        
        for criterion, match in zip(criteria, matches):
            weight = criterion.get('weight', 1)
            match_status = match.get('status', 'not_covered')
            
            # Score based on match status
            if match_status == 'covered':
                points = 1.0
            elif match_status == 'partially_covered':
                points = 0.5
            else:
                points = 0.0
            
            weighted_score += points * weight
        
        return (weighted_score / total_weight) * 100.0


def main():
    """CLI entry point."""
    if len(sys.argv) < 3:
        print("Usage: python agent.py <project_path> <rubric_path> [config_path]")
        sys.exit(1)
    
    project_path = sys.argv[1]
    rubric_path = sys.argv[2]
    config_path = sys.argv[3] if len(sys.argv) > 3 else None
    
    try:
        agent = SubmissionAgent(project_path, rubric_path, config_path)
        result = agent.run()
        
        # Exit with appropriate code
        sys.exit(0 if result['is_ready'] else 1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

