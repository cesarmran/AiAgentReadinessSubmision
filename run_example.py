"""
Example script to run the submission agent on the sample project.
"""

import sys
from pathlib import Path
from submission_agent import SubmissionAgent

if __name__ == "__main__":
    # Get paths relative to this script
    script_dir = Path(__file__).parent
    project_path = script_dir / "sample_project"
    rubric_path = script_dir / "sample_project" / "rubric.txt"
    
    print("=" * 60)
    print("Auto-Submission Readiness Agent - Example Run")
    print("=" * 60)
    print()
    
    try:
        agent = SubmissionAgent(
            project_path=str(project_path),
            rubric_path=str(rubric_path)
        )
        
        result = agent.run()
        
        print()
        print("=" * 60)
        print("Summary:")
        print(f"  Status: {result['status']}")
        print(f"  Score: {result['score']:.1f}%")
        print(f"  Report: {result['report_path']}")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

