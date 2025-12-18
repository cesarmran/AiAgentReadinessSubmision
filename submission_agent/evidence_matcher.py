"""
Evidence matcher that uses AI to match rubric criteria with project evidence.
Determines if each criterion is covered, partially covered, or not covered.
"""

from typing import Dict, List, Optional
import json

try:
    import openai
except ImportError:
    openai = None


class EvidenceMatcher:
    """Matches rubric criteria with project evidence using AI reasoning."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the evidence matcher.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
        """
        self.api_key = api_key or self._get_api_key()
        if self.api_key and openai:
            openai.api_key = self.api_key
    
    def _get_api_key(self) -> Optional[str]:
        """Get API key from environment variable."""
        import os
        return os.getenv('OPENAI_API_KEY')
    
    def match(self, criteria: List[Dict], project_data: Dict) -> List[Dict]:
        """
        Match each rubric criterion with project evidence.
        
        Args:
            criteria: List of rubric criteria
            project_data: Project scan data from ProjectScanner
            
        Returns:
            List of match results, one per criterion:
            {
                'criterion': str,
                'status': 'covered' | 'partially_covered' | 'not_covered',
                'confidence': float,
                'evidence': List[str],
                'reasoning': str,
                'suggestions': List[str]
            }
        """
        matches = []
        
        for criterion in criteria:
            if self.api_key and openai:
                match_result = self._match_with_ai(criterion, project_data)
            else:
                match_result = self._match_rule_based(criterion, project_data)
            
            matches.append(match_result)
        
        return matches
    
    def _match_with_ai(self, criterion: Dict, project_data: Dict) -> Dict:
        """Use AI to intelligently match criterion with project evidence."""
        criterion_desc = criterion.get('description', '')
        expected_keywords = criterion.get('expected_keywords', [])
        
        # Prepare project summary for AI
        project_summary = self._prepare_project_summary(project_data)
        
        prompt = f"""You are evaluating a student project submission against a rubric criterion.

Criterion: {criterion.get('criterion', 'Unknown')}
Description: {criterion_desc}
Expected keywords/indicators: {', '.join(expected_keywords) if expected_keywords else 'None specified'}

Project Summary:
{project_summary}

Determine if this criterion is:
- "covered": Strong evidence exists in the project
- "partially_covered": Some evidence exists but incomplete
- "not_covered": No clear evidence found

Return JSON with:
{{
    "status": "covered" | "partially_covered" | "not_covered",
    "confidence": 0.0-1.0,
    "evidence": ["list of specific evidence found"],
    "reasoning": "brief explanation",
    "suggestions": ["actionable suggestions if not fully covered"]
}}"""

        try:
            # Try new OpenAI API (v1.0+) first
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a rubric evaluator. Return only valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=500
                )
                result_text = response.choices[0].message.content.strip()
            except (ImportError, AttributeError):
                # Fall back to old API format
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a rubric evaluator. Return only valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=500
                )
                result_text = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            result = json.loads(result_text)
            
            return {
                'criterion': criterion.get('criterion', 'Unknown'),
                'status': result.get('status', 'not_covered'),
                'confidence': float(result.get('confidence', 0.0)),
                'evidence': result.get('evidence', []),
                'reasoning': result.get('reasoning', ''),
                'suggestions': result.get('suggestions', [])
            }
        except Exception as e:
            print(f"AI matching error for criterion '{criterion.get('criterion')}': {e}")
            return self._match_rule_based(criterion, project_data)
    
    def _match_rule_based(self, criterion: Dict, project_data: Dict) -> Dict:
        """Fallback rule-based matching."""
        criterion_name = criterion.get('criterion', '')
        description = criterion.get('description', '').lower()
        expected_keywords = [kw.lower() for kw in criterion.get('expected_keywords', [])]
        
        # Search for evidence in project
        evidence = []
        keyword_matches = 0
        
        # Check file names
        for file_info in project_data.get('files', []):
            file_name = file_info['name'].lower()
            file_path = file_info['path'].lower()
            
            # Check if file name matches keywords
            for keyword in expected_keywords:
                if keyword in file_name or keyword in file_path:
                    evidence.append(f"File found: {file_info['path']}")
                    keyword_matches += 1
        
        # Check content previews
        for file_info in project_data.get('files', []):
            content = file_info.get('content_preview', '').lower()
            if not content:
                continue
            
            for keyword in expected_keywords:
                if keyword in content:
                    # Check if this file is already in evidence list
                    file_already_found = False
                    for e in evidence:
                        if ': ' in e:
                            try:
                                if file_info['path'] in e.split(': ', 1)[1]:
                                    file_already_found = True
                                    break
                            except IndexError:
                                pass
                        elif file_info['path'] in e:
                            file_already_found = True
                            break
                    
                    if not file_already_found:
                        evidence.append(f"Content in {file_info['path']} mentions '{keyword}'")
                        keyword_matches += 1
        
        # Determine status
        total_keywords = len(expected_keywords) if expected_keywords else 1
        match_ratio = keyword_matches / total_keywords if total_keywords > 0 else 0
        
        if match_ratio >= 0.7:
            status = 'covered'
            confidence = min(0.9, 0.5 + match_ratio * 0.4)
        elif match_ratio >= 0.3:
            status = 'partially_covered'
            confidence = 0.5
        else:
            status = 'not_covered'
            confidence = 0.3
        
        suggestions = []
        if status != 'covered':
            if not expected_keywords:
                suggestions.append(f"Add content related to: {criterion_name}")
            else:
                missing = [kw for kw in expected_keywords if not any(kw in e.lower() for e in evidence)]
                if missing:
                    suggestions.append(f"Add evidence for: {', '.join(missing[:3])}")
        
        return {
            'criterion': criterion_name,
            'status': status,
            'confidence': confidence,
            'evidence': evidence[:5],  # Limit to 5 items
            'reasoning': f"Found {keyword_matches}/{total_keywords} keyword matches",
            'suggestions': suggestions
        }
    
    def _prepare_project_summary(self, project_data: Dict) -> str:
        """Prepare a concise summary of the project for AI analysis."""
        summary_parts = []
        
        # File structure
        code_files = project_data.get('code_files', [])
        doc_files = project_data.get('documentation_files', [])
        empty_files = project_data.get('empty_files', [])
        
        summary_parts.append(f"Total files: {len(project_data.get('files', []))}")
        summary_parts.append(f"Code files: {len(code_files)}")
        summary_parts.append(f"Documentation files: {len(doc_files)}")
        
        if empty_files:
            summary_parts.append(f"Empty files: {len(empty_files)}")
        
        # Key files
        summary_parts.append("\nKey files:")
        for file_info in project_data.get('files', [])[:10]:
            file_desc = f"  - {file_info['path']}"
            if file_info.get('is_code'):
                file_desc += f" (code, {file_info.get('line_count', 0)} lines"
                if file_info.get('has_functions'):
                    file_desc += ", has functions"
                if file_info.get('has_classes'):
                    file_desc += ", has classes"
                file_desc += ")"
            elif file_info.get('is_documentation'):
                file_desc += f" (documentation, {file_info.get('line_count', 0)} lines)"
            summary_parts.append(file_desc)
        
        # Structure
        structure = project_data.get('structure', [])
        if structure:
            summary_parts.append("\nProject structure:")
            summary_parts.extend([f"  {item}" for item in structure[:15]])
        
        return "\n".join(summary_parts)

