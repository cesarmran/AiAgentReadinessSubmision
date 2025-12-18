"""
Rubric parser that extracts structured criteria from PDF or text rubrics.
Uses AI to intelligently parse rubric documents and extract requirements.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional

try:
    import openai
except ImportError:
    openai = None


class RubricParser:
    """Parses rubric files to extract structured criteria."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the rubric parser.
        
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
    
    def parse(self, rubric_path: Path) -> List[Dict]:
        """
        Parse a rubric file and extract structured criteria.
        
        Args:
            rubric_path: Path to rubric file (PDF or text)
            
        Returns:
            List of criteria dictionaries with structure:
            {
                'criterion': str,
                'weight': float,
                'description': str,
                'expected_keywords': List[str]
            }
        """
        # Read rubric content
        content = self._read_file(rubric_path)
        
        # Try AI-powered parsing first
        if self.api_key and openai:
            try:
                criteria = self._parse_with_ai(content)
                if criteria:
                    return criteria
            except Exception as e:
                print(f"AI parsing failed, falling back to rule-based: {e}")
        
        # Fallback to rule-based parsing
        return self._parse_rule_based(content)
    
    def _read_file(self, rubric_path: Path) -> str:
        """Read rubric file content, handling PDF and text files."""
        suffix = rubric_path.suffix.lower()
        
        if suffix == '.pdf':
            return self._read_pdf(rubric_path)
        elif suffix in ['.txt', '.md']:
            with open(rubric_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            # Try as text file
            try:
                with open(rubric_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except:
                raise ValueError(f"Unsupported file format: {suffix}")
    
    def _read_pdf(self, pdf_path: Path) -> str:
        """Extract text from PDF file."""
        try:
            import PyPDF2
        except ImportError:
            print("Warning: PyPDF2 not installed. Install with: pip install PyPDF2")
            return ""
        
        try:
            text = ""
            with open(pdf_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    
    def _parse_with_ai(self, content: str) -> List[Dict]:
        """Use AI to intelligently parse rubric content."""
        prompt = f"""Parse the following rubric and extract all grading criteria. 
Return a JSON array where each criterion has:
- criterion: brief name/title
- weight: numeric weight/points (default 1 if not specified)
- description: full description of what's required
- expected_keywords: list of keywords that indicate evidence for this criterion

Rubric content:
{content[:3000]}

Return only valid JSON array, no other text."""

        try:
            # Try new OpenAI API (v1.0+) first
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a rubric parser. Return only valid JSON arrays."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=2000
                )
                result = response.choices[0].message.content.strip()
            except (ImportError, AttributeError):
                # Fall back to old API format
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a rubric parser. Return only valid JSON arrays."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=2000
                )
                result = response.choices[0].message.content.strip()
            
            import json
            # Remove markdown code blocks if present
            result = re.sub(r'```json\n?', '', result)
            result = re.sub(r'```\n?', '', result)
            criteria = json.loads(result)
            
            # Normalize structure
            normalized = []
            for c in criteria:
                normalized.append({
                    'criterion': c.get('criterion', 'Unknown'),
                    'weight': float(c.get('weight', c.get('points', 1))),
                    'description': c.get('description', ''),
                    'expected_keywords': c.get('expected_keywords', [])
                })
            
            return normalized
        except Exception as e:
            print(f"AI parsing error: {e}")
            return []
    
    def _parse_rule_based(self, content: str) -> List[Dict]:
        """Fallback rule-based parsing for rubrics."""
        criteria = []
        
        # Pattern 1: "1. Name (30 points)" followed by description lines
        # This handles the format in the sample rubric
        pattern1 = r'(?i)(\d+)[\.\)]\s*([^(]+?)\s*\((\d+)\s*(?:points?|%)\)\s*\n((?:[^\n]+\n)+?)(?=\n\d+[\.\)]|\n\n\n|\Z)'
        matches = re.finditer(pattern1, content, re.MULTILINE | re.DOTALL)
        for match in matches:
            criterion_name = match.group(2).strip()
            weight = float(match.group(3))
            description = match.group(4).strip()
            
            # Extract "Expected:" keywords if present
            expected_match = re.search(r'Expected:\s*([^\n]+)', description, re.IGNORECASE)
            if expected_match:
                keywords = [kw.strip() for kw in expected_match.group(1).split(',')]
            else:
                keywords = self._extract_keywords(description)
            
            criteria.append({
                'criterion': criterion_name,
                'weight': weight,
                'description': description,
                'expected_keywords': keywords
            })
        
        # Pattern 2: "1. Name: points description" (single line format)
        if not criteria:
            pattern2 = r'(?i)(\d+)[\.\)]\s*([^:]+?)[:\-]\s*(\d+)\s*(?:points?|%)?\s*[:\-]?\s*(.+?)(?=\n\d+[\.\)]|\n\n|\Z)'
            matches = re.finditer(pattern2, content, re.MULTILINE | re.DOTALL)
            for match in matches:
                groups = match.groups()
                if len(groups) >= 3:
                    criterion_name = groups[1].strip()
                    weight = float(groups[2])
                    description = groups[3].strip()
                    keywords = self._extract_keywords(description)
                    
                    criteria.append({
                        'criterion': criterion_name,
                        'weight': weight,
                        'description': description,
                        'expected_keywords': keywords
                    })
        
        # Pattern 3: Bullet points
        if not criteria:
            pattern3 = r'(?i)[•\-\*]\s*([^:]+?)[:\-]\s*(\d+)\s*(?:points?|%)?\s*[:\-]?\s*(.+?)(?=\n[•\-\*]|\n\n|\Z)'
            matches = re.finditer(pattern3, content, re.MULTILINE | re.DOTALL)
            for match in matches:
                criterion_name = match.group(1).strip()
                weight = float(match.group(2))
                description = match.group(3).strip()
                keywords = self._extract_keywords(description)
                
                criteria.append({
                    'criterion': criterion_name,
                    'weight': weight,
                    'description': description,
                    'expected_keywords': keywords
                })
        
        # If no structured criteria found, try to extract sections
        if not criteria:
            criteria = self._parse_sections(content)
        
        return criteria
    
    def _parse_sections(self, content: str) -> List[Dict]:
        """Parse rubric by looking for section headers."""
        criteria = []
        
        # Look for headers (all caps, bold markers, etc.)
        section_pattern = r'(?i)^([A-Z][A-Z\s]+?)[:\-]?\s*\n(.+?)(?=^[A-Z][A-Z\s]+?:|\Z)'
        matches = re.finditer(section_pattern, content, re.MULTILINE | re.DOTALL)
        
        for match in matches:
            criterion_name = match.group(1).strip()
            description = match.group(2).strip()
            keywords = self._extract_keywords(description)
            
            criteria.append({
                'criterion': criterion_name,
                'weight': 1.0,  # Default weight
                'description': description,
                'expected_keywords': keywords
            })
        
        return criteria
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract relevant keywords from text that indicate evidence."""
        # Common evidence indicators
        evidence_patterns = [
            r'\b(code|function|class|algorithm|implementation|program)\b',
            r'\b(test|testing|test case|unit test)\b',
            r'\b(documentation|comment|docstring|readme)\b',
            r'\b(diagram|chart|graph|visualization)\b',
            r'\b(report|analysis|write-up|summary)\b',
        ]
        
        keywords = []
        text_lower = text.lower()
        
        for pattern in evidence_patterns:
            matches = re.findall(pattern, text_lower)
            keywords.extend(matches)
        
        # Also extract important nouns (simplified)
        important_words = re.findall(r'\b([a-z]{4,})\b', text_lower)
        # Filter common words
        common_words = {'that', 'this', 'with', 'from', 'will', 'should', 'must', 'have', 'been'}
        keywords.extend([w for w in important_words[:5] if w not in common_words])
        
        return list(set(keywords[:10]))  # Limit to 10 unique keywords

