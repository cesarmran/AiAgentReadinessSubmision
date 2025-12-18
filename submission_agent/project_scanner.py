"""
Project scanner that analyzes project structure, files, and content.
Extracts metadata about the project to match against rubric criteria.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional
import mimetypes


class ProjectScanner:
    """Scans and analyzes project structure and content."""
    
    def __init__(self, project_path: Path):
        """
        Initialize the project scanner.
        
        Args:
            project_path: Path to the project directory
        """
        self.project_path = Path(project_path).resolve()
    
    def scan(self) -> Dict:
        """
        Perform comprehensive scan of the project.
        
        Returns:
            Dictionary containing:
            - files: List of file metadata
            - structure: Directory structure
            - code_files: List of code files
            - documentation_files: List of documentation files
            - empty_files: List of empty files
            - file_sizes: Dictionary of file sizes
        """
        files = []
        code_files = []
        documentation_files = []
        empty_files = []
        file_sizes = {}
        structure = []
        
        # Walk through project directory
        for root, dirs, filenames in os.walk(self.project_path):
            # Skip common ignore directories
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.venv', 'venv', 'node_modules', '.idea']]
            
            root_path = Path(root)
            rel_root = root_path.relative_to(self.project_path)
            
            for filename in filenames:
                # Skip common ignore files
                if filename.startswith('.') and filename not in ['.gitignore', '.env']:
                    continue
                
                file_path = root_path / filename
                rel_path = rel_root / filename
                
                try:
                    file_info = self._analyze_file(file_path, rel_path)
                    files.append(file_info)
                    
                    # Categorize files
                    if file_info['is_code']:
                        code_files.append(file_info)
                    if file_info['is_documentation']:
                        documentation_files.append(file_info)
                    if file_info['is_empty']:
                        empty_files.append(file_info)
                    
                    file_sizes[str(rel_path)] = file_info['size']
                    
                except Exception as e:
                    # Skip files that can't be read
                    continue
        
        # Build structure tree
        structure = self._build_structure_tree()
        
        return {
            'files': files,
            'structure': structure,
            'code_files': code_files,
            'documentation_files': documentation_files,
            'empty_files': empty_files,
            'file_sizes': file_sizes,
            'project_path': str(self.project_path)
        }
    
    def _analyze_file(self, file_path: Path, rel_path: Path) -> Dict:
        """Analyze a single file and extract metadata."""
        file_info = {
            'path': str(rel_path),
            'name': file_path.name,
            'extension': file_path.suffix.lower(),
            'size': file_path.stat().st_size,
            'is_code': False,
            'is_documentation': False,
            'is_empty': False,
            'line_count': 0,
            'has_functions': False,
            'has_classes': False,
            'has_comments': False,
            'content_preview': '',
            'mime_type': mimetypes.guess_type(str(file_path))[0] or 'unknown'
        }
        
        # Check if empty
        if file_info['size'] == 0:
            file_info['is_empty'] = True
            return file_info
        
        # Determine file type
        ext = file_info['extension']
        code_extensions = {'.py', '.js', '.java', '.cpp', '.c', '.cs', '.go', '.rs', '.ts', '.jsx', '.tsx', '.html', '.css'}
        doc_extensions = {'.md', '.txt', '.pdf', '.doc', '.docx', '.rst'}
        
        file_info['is_code'] = ext in code_extensions
        file_info['is_documentation'] = ext in doc_extensions
        
        # Read and analyze content for code files
        if file_info['is_code']:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    lines = content.split('\n')
                    file_info['line_count'] = len(lines)
                    
                    # Check for code patterns
                    file_info['has_functions'] = self._has_functions(content, ext)
                    file_info['has_classes'] = self._has_classes(content, ext)
                    file_info['has_comments'] = self._has_comments(content, ext)
                    
                    # Store preview (first 500 chars)
                    file_info['content_preview'] = content[:500]
                    
            except Exception:
                pass
        
        # Read documentation files
        elif file_info['is_documentation']:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    file_info['line_count'] = len(content.split('\n'))
                    file_info['content_preview'] = content[:1000]
            except Exception:
                pass
        
        return file_info
    
    def _has_functions(self, content: str, ext: str) -> bool:
        """Check if file contains function definitions."""
        if ext == '.py':
            return bool(re.search(r'\bdef\s+\w+\s*\(', content))
        elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
            return bool(re.search(r'\bfunction\s+\w+\s*\(|const\s+\w+\s*=\s*\(|=>', content))
        elif ext in {'.java', '.cpp', '.c', '.cs'}:
            return bool(re.search(r'\w+\s+\w+\s*\([^)]*\)\s*\{', content))
        return False
    
    def _has_classes(self, content: str, ext: str) -> bool:
        """Check if file contains class definitions."""
        class_patterns = {
            '.py': r'\bclass\s+\w+',
            '.js': r'\bclass\s+\w+',
            '.java': r'\bclass\s+\w+',
            '.cpp': r'\bclass\s+\w+',
            '.cs': r'\bclass\s+\w+',
        }
        pattern = class_patterns.get(ext, r'\bclass\s+\w+')
        return bool(re.search(pattern, content))
    
    def _has_comments(self, content: str, ext: str) -> bool:
        """Check if file contains comments."""
        comment_patterns = {
            '.py': r'#|""".*"""|\'\'\'.*\'\'\'',
            '.js': r'//|/\*.*\*/',
            '.java': r'//|/\*.*\*/',
            '.cpp': r'//|/\*.*\*/',
            '.c': r'//|/\*.*\*/',
        }
        pattern = comment_patterns.get(ext, r'//|#|/\*')
        return bool(re.search(pattern, content, re.DOTALL))
    
    def _build_structure_tree(self) -> List[str]:
        """Build a simple directory structure representation."""
        structure = []
        
        def add_to_structure(path: Path, prefix: str = ""):
            try:
                items = sorted(path.iterdir())
                dirs = [d for d in items if d.is_dir() and d.name not in ['.git', '__pycache__', '.venv', 'venv']]
                files = [f for f in items if f.is_file() and not f.name.startswith('.')]
                
                for item in dirs + files:
                    structure.append(f"{prefix}{item.name}/" if item.is_dir() else f"{prefix}{item.name}")
                    if item.is_dir():
                        add_to_structure(item, prefix + "  ")
            except PermissionError:
                pass
        
        add_to_structure(self.project_path)
        return structure

