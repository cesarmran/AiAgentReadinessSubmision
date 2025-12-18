# Auto-Submission Readiness Agent

An AI-powered automation tool that helps students verify their assignments are ready for submission by automatically checking them against rubric criteria.

## Problem

As a student, the most error-prone part of a submission isn't usually the content quality, but the repetitive pre-submission process: verifying all rubric criteria are covered, files have the correct format, no mandatory sections are missing, and the structure meets requirements. This process repeats across almost every course, consumes time, and generates last-minute errors that affect grades even when the technical work is correct.

## Solution

This agent automates the submission readiness check by:

1. **Parsing Rubrics** - Extracts structured criteria from PDF or text rubrics
2. **Scanning Projects** - Analyzes project structure, files, and content
3. **Matching Evidence** - Uses AI to intelligently match rubric criteria with actual project evidence
4. **Generating Reports** - Creates a detailed markdown report showing readiness status, scores, and actionable recommendations

## Features

- **Automatic Rubric Parsing**: Extracts criteria, weights, and requirements from PDF or text files
- **Project Analysis**: Scans file structure, code files, documentation, and content
- **AI-Powered Matching**: Uses GPT to intelligently determine if criteria are covered
- **Readiness Scoring**: Calculates overall readiness percentage based on weighted criteria
- **Detailed Reports**: Generates comprehensive markdown reports with evidence, reasoning, and suggestions
- **Gate Check**: Provides clear "ready" or "not ready" status with 80% threshold

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Set your OpenAI API key for AI-powered matching:
```bash
# Linux/Mac
export OPENAI_API_KEY=your_api_key_here

# Windows PowerShell
$env:OPENAI_API_KEY="your_api_key_here"
```

3. Run the example:
```bash
python run_example.py
```

This will analyze the sample project and generate a submission report.

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set your OpenAI API key (optional, but recommended for best results):

```bash
export OPENAI_API_KEY=your_api_key_here
```

On Windows:
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

**Note:** The agent works without an API key using rule-based matching, but AI-powered matching provides better accuracy.

## Usage

### Basic Usage

```bash
python -m submission_agent.agent <project_path> <rubric_path>
```

Example:
```bash
python -m submission_agent.agent ./my_project ./rubric.pdf
```

### With Configuration File

```bash
python -m submission_agent.agent <project_path> <rubric_path> <config_path>
```

Example:
```bash
python -m submission_agent.agent ./my_project ./rubric.pdf ./submission_agent/config.yaml
```

### Python API

```python
from submission_agent import SubmissionAgent

agent = SubmissionAgent(
    project_path="./my_project",
    rubric_path="./rubric.pdf",
    config_path="./config.yaml"  # optional
)

result = agent.run()

print(f"Status: {result['status']}")
print(f"Score: {result['score']:.1f}%")
print(f"Report: {result['report_path']}")
```

## How It Works

1. **Rubric Parser** (`rubric_parser.py`)
   - Reads PDF or text rubric files
   - Uses AI to extract structured criteria, weights, and expected keywords
   - Falls back to rule-based parsing if AI is unavailable

2. **Project Scanner** (`project_scanner.py`)
   - Walks through project directory
   - Analyzes file structure, types, sizes, and content
   - Identifies code files, documentation, empty files
   - Extracts metadata (functions, classes, comments, line counts)

3. **Evidence Matcher** (`evidence_matcher.py`)
   - Uses AI to match each rubric criterion with project evidence
   - Determines status: covered, partially covered, or not covered
   - Provides reasoning and suggestions for improvement

4. **Report Generator** (`report_generator.py`)
   - Creates detailed markdown report
   - Shows overall status and score
   - Breaks down each criterion with evidence and recommendations
   - Lists action items for improvement

## Output

The agent generates a `submission_report.md` file in your project directory containing:

- Overall readiness status and score
- Detailed breakdown of each criterion
- Evidence found for each criterion
- Reasoning and analysis
- Actionable recommendations
- Project structure summary

## Example Report Structure

```markdown
# Submission Readiness Report

## ✅ Overall Status: READY TO SUBMIT
**Readiness Score: 85.0%**

## Criteria Breakdown

### ✅ Algorithm Implementation (Weight: 30)
**Status:** Covered
**Confidence:** 90%
**Evidence Found:**
- File found: src/algorithm.py
- Content in src/algorithm.py mentions 'function'

### ⚠️ Documentation (Weight: 20)
**Status:** Partially Covered
**Recommendations:**
- Add more detailed docstrings to functions
```

## Configuration

Edit `config.yaml` to customize requirements for specific classes:

- Required files and directories
- Naming conventions
- Minimum/maximum requirements
- Ignore patterns

## Requirements

- Python 3.7+
- OpenAI API key (optional but recommended)
- PyPDF2 for PDF rubric parsing

## Limitations

- AI matching requires OpenAI API key for best results
- PDF parsing quality depends on PDF structure
- Large projects may take longer to analyze
- Works best with structured rubrics

## Future Enhancements

- Support for more file formats
- Integration with learning management systems
- Batch processing for multiple assignments
- Custom rule definitions
- Historical tracking of submission readiness

## License

This project is provided as-is for educational purposes.

