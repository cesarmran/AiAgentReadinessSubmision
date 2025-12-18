"""
Report generator that creates a markdown submission readiness report.
"""

from pathlib import Path
from typing import Dict, List
from datetime import datetime


class ReportGenerator:
    """Generates markdown submission readiness reports."""
    
    def generate(
        self,
        project_path: Path,
        criteria: List[Dict],
        project_data: Dict,
        matches: List[Dict],
        score: float,
        is_ready: bool
    ) -> Path:
        """
        Generate a submission readiness report.
        
        Args:
            project_path: Path to the project
            criteria: List of rubric criteria
            project_data: Project scan data
            matches: Match results for each criterion
            score: Overall readiness score
            is_ready: Whether submission is ready
            
        Returns:
            Path to the generated report file
        """
        report_path = Path(project_path) / "submission_report.md"
        
        lines = []
        
        # Header
        lines.append("# Submission Readiness Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Project:** {project_path.name}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # Overall Status
        status_icon = "✅" if is_ready else "❌"
        status_text = "READY TO SUBMIT" if is_ready else "NOT READY - REVIEW REQUIRED"
        lines.append(f"## {status_icon} Overall Status: {status_text}")
        lines.append("")
        lines.append(f"**Readiness Score: {score:.1f}%**")
        lines.append("")
        
        if not is_ready:
            lines.append("⚠️ **This submission requires attention before uploading.**")
            lines.append("")
        
        lines.append("---")
        lines.append("")
        
        # Criteria Breakdown
        lines.append("## Criteria Breakdown")
        lines.append("")
        
        for criterion, match in zip(criteria, matches):
            criterion_name = criterion.get('criterion', 'Unknown')
            weight = criterion.get('weight', 1)
            status = match.get('status', 'not_covered')
            confidence = match.get('confidence', 0.0)
            
            # Status icon
            if status == 'covered':
                icon = "✅"
            elif status == 'partially_covered':
                icon = "⚠️"
            else:
                icon = "❌"
            
            lines.append(f"### {icon} {criterion_name} (Weight: {weight})")
            lines.append("")
            lines.append(f"**Status:** {status.replace('_', ' ').title()}")
            lines.append(f"**Confidence:** {confidence * 100:.0f}%")
            lines.append("")
            
            # Description
            description = criterion.get('description', '')
            if description:
                lines.append(f"*{description}*")
                lines.append("")
            
            # Evidence
            evidence = match.get('evidence', [])
            if evidence:
                lines.append("**Evidence Found:**")
                for ev in evidence:
                    lines.append(f"- {ev}")
                lines.append("")
            
            # Reasoning
            reasoning = match.get('reasoning', '')
            if reasoning:
                lines.append(f"**Analysis:** {reasoning}")
                lines.append("")
            
            # Suggestions
            suggestions = match.get('suggestions', [])
            if suggestions:
                lines.append("**Recommendations:**")
                for suggestion in suggestions:
                    lines.append(f"- {suggestion}")
                lines.append("")
            
            lines.append("---")
            lines.append("")
        
        # Project Structure Summary
        lines.append("## Project Structure Summary")
        lines.append("")
        
        code_files = project_data.get('code_files', [])
        doc_files = project_data.get('documentation_files', [])
        empty_files = project_data.get('empty_files', [])
        
        lines.append(f"- **Total Files:** {len(project_data.get('files', []))}")
        lines.append(f"- **Code Files:** {len(code_files)}")
        lines.append(f"- **Documentation Files:** {len(doc_files)}")
        
        if empty_files:
            lines.append(f"- **⚠️ Empty Files:** {len(empty_files)}")
            for empty_file in empty_files[:5]:
                lines.append(f"  - `{empty_file['path']}`")
        
        lines.append("")
        
        # Key Files
        if code_files or doc_files:
            lines.append("### Key Files")
            lines.append("")
            
            if code_files:
                lines.append("**Code Files:**")
                for file_info in code_files[:10]:
                    file_line = f"- `{file_info['path']}`"
                    if file_info.get('line_count'):
                        file_line += f" ({file_info['line_count']} lines)"
                    lines.append(file_line)
                lines.append("")
            
            if doc_files:
                lines.append("**Documentation Files:**")
                for file_info in doc_files[:10]:
                    file_line = f"- `{file_info['path']}`"
                    if file_info.get('line_count'):
                        file_line += f" ({file_info['line_count']} lines)"
                    lines.append(file_line)
                lines.append("")
        
        # Action Items
        lines.append("## Action Items")
        lines.append("")
        
        all_suggestions = []
        for match in matches:
            if match.get('status') != 'covered':
                all_suggestions.extend(match.get('suggestions', []))
        
        if all_suggestions:
            for i, suggestion in enumerate(set(all_suggestions), 1):
                lines.append(f"{i}. {suggestion}")
        else:
            lines.append("✅ No action items - all criteria appear to be met!")
        
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*This report was automatically generated by the Submission Readiness Agent.*")
        
        # Write report
        report_content = "\n".join(lines)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return report_path

