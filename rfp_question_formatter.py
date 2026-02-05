"""
RFP Question Formatter

Utility for formatting RFP responses using the Visa RFP Q&A standard.
Ensures consistent, data-driven answers following the three-part format.
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json


class RFPQuestionFormatter:
    """
    Format RFP responses using the standardized Visa Q&A format.

    Format Structure:
    - instruction: The RFP question
    - input: Additional context/requirements (optional)
    - output: Comprehensive, data-driven answer
    """

    def __init__(self, qa_file: str = "data/visa_rfp_qa_complete.xlsx"):
        """
        Initialize formatter with reference Q&A dataset.

        Args:
            qa_file: Path to Visa RFP Q&A Excel file
        """
        self.qa_file = Path(qa_file)
        self.qa_data = None
        self._load_qa_data()

    def _load_qa_data(self):
        """Load reference Q&A dataset"""
        if self.qa_file.exists():
            self.qa_data = pd.read_excel(self.qa_file, sheet_name="Visa RFP Q&A")
            print(f"Loaded {len(self.qa_data)} reference Q&A pairs")
        else:
            print(f"Warning: Q&A file not found at {self.qa_file}")
            self.qa_data = None

    def format_answer(
        self,
        instruction: str,
        input_context: Optional[str] = None,
        answer: Optional[str] = None,
        reference_similar: bool = True
    ) -> Dict[str, str]:
        """
        Format an RFP answer using the standard structure.

        Args:
            instruction: The RFP question
            input_context: Additional context/requirements
            answer: The answer (if not provided, searches for similar)
            reference_similar: Whether to find similar Q&A for reference

        Returns:
            Formatted response dictionary
        """
        response = {
            "instruction": instruction,
            "input": input_context or "",
            "output": answer or ""
        }

        # Find similar questions if requested
        if reference_similar and self.qa_data is not None:
            similar = self.find_similar_questions(instruction, top_k=3)
            response["similar_references"] = similar

        return response

    def find_similar_questions(
        self,
        query: str,
        top_k: int = 3
    ) -> List[Dict[str, str]]:
        """
        Find similar questions from reference dataset.

        Args:
            query: Question to search for
            top_k: Number of similar questions to return

        Returns:
            List of similar Q&A pairs
        """
        if self.qa_data is None:
            return []

        # Simple keyword matching (can be enhanced with embeddings)
        query_lower = query.lower()
        query_words = set(query_lower.split())

        similarities = []
        for idx, row in self.qa_data.iterrows():
            instruction = str(row['instruction']).lower()
            instruction_words = set(instruction.split())

            # Jaccard similarity
            intersection = len(query_words & instruction_words)
            union = len(query_words | instruction_words)
            similarity = intersection / union if union > 0 else 0

            similarities.append({
                'id': row['ID'],
                'instruction': row['instruction'],
                'input': row['input'] if pd.notna(row['input']) else "",
                'output': row['output'],
                'similarity': similarity
            })

        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        return similarities[:top_k]

    def get_qa_by_id(self, qa_id: int) -> Optional[Dict[str, str]]:
        """
        Get specific Q&A by ID.

        Args:
            qa_id: ID of Q&A pair (1-20)

        Returns:
            Q&A pair dictionary or None
        """
        if self.qa_data is None:
            return None

        row = self.qa_data[self.qa_data['ID'] == qa_id]
        if len(row) == 0:
            return None

        row = row.iloc[0]
        return {
            'id': row['ID'],
            'instruction': row['instruction'],
            'input': row['input'] if pd.notna(row['input']) else "",
            'output': row['output']
        }

    def list_all_questions(self) -> List[Tuple[int, str]]:
        """
        List all available questions in reference dataset.

        Returns:
            List of (ID, question) tuples
        """
        if self.qa_data is None:
            return []

        return [(row['ID'], row['instruction']) for _, row in self.qa_data.iterrows()]

    def validate_answer_format(self, answer: Dict[str, str]) -> Tuple[bool, List[str]]:
        """
        Validate an answer follows the required format.

        Args:
            answer: Answer dictionary to validate

        Returns:
            (is_valid, list of issues)
        """
        issues = []

        # Check required fields
        if 'instruction' not in answer or not answer['instruction']:
            issues.append("Missing 'instruction' (question)")

        if 'output' not in answer or not answer['output']:
            issues.append("Missing 'output' (answer)")

        # Check answer quality (basic heuristics)
        if 'output' in answer:
            output = answer['output']

            # Should have specific numbers
            if not any(char.isdigit() for char in output):
                issues.append("Answer lacks specific numbers/data")

            # Should be comprehensive (at least 200 characters)
            if len(output) < 200:
                issues.append("Answer seems too brief (< 200 chars)")

            # Should have geographic breakdown for delivery questions
            if 'site' in answer.get('instruction', '').lower() or 'location' in answer.get('instruction', '').lower():
                if not any(region in output for region in ['AMERICAS', 'EMEA', 'APAC', 'LATAM']):
                    issues.append("Delivery question lacks regional breakdown")

        return (len(issues) == 0, issues)

    def export_formatted_answers(
        self,
        answers: List[Dict[str, str]],
        output_file: str,
        format: str = 'json'
    ):
        """
        Export formatted answers to file.

        Args:
            answers: List of answer dictionaries
            output_file: Output file path
            format: Output format ('json', 'xlsx', 'md')
        """
        output_path = Path(output_file)

        if format == 'json':
            with open(output_path, 'w') as f:
                json.dump(answers, f, indent=2)

        elif format == 'xlsx':
            df = pd.DataFrame(answers)
            df.to_excel(output_path, index=False, sheet_name='RFP Responses')

        elif format == 'md':
            with open(output_path, 'w') as f:
                f.write("# RFP Responses\n\n")
                for i, answer in enumerate(answers, 1):
                    f.write(f"## Question {i}\n\n")
                    f.write(f"**Question**: {answer['instruction']}\n\n")
                    if answer.get('input'):
                        f.write(f"**Context**: {answer['input']}\n\n")
                    f.write(f"**Answer**: {answer['output']}\n\n")
                    f.write("---\n\n")

        print(f"Exported {len(answers)} answers to {output_path}")


# CLI interface for standalone usage
if __name__ == "__main__":
    import sys
    import argparse

    parser = argparse.ArgumentParser(description="RFP Question Formatter")
    parser.add_argument('command', choices=['list', 'get', 'search', 'validate'],
                       help='Command to execute')
    parser.add_argument('--id', type=int, help='Q&A ID to retrieve')
    parser.add_argument('--query', '-q', help='Search query')
    parser.add_argument('--answer-file', help='Answer file to validate (JSON)')
    parser.add_argument('--top-k', type=int, default=3, help='Number of results')

    args = parser.parse_args()

    # Initialize formatter
    formatter = RFPQuestionFormatter()

    if args.command == 'list':
        print("\n=== Available Reference Questions ===\n")
        for qa_id, question in formatter.list_all_questions():
            print(f"{qa_id}. {question}")

    elif args.command == 'get':
        if not args.id:
            print("Error: --id required for get command")
            sys.exit(1)

        qa = formatter.get_qa_by_id(args.id)
        if qa:
            print(f"\n=== Q&A #{qa['id']} ===\n")
            print(f"Question: {qa['instruction']}\n")
            if qa['input']:
                print(f"Context: {qa['input']}\n")
            print(f"Answer: {qa['output']}\n")
        else:
            print(f"Q&A #{args.id} not found")

    elif args.command == 'search':
        if not args.query:
            print("Error: --query required for search command")
            sys.exit(1)

        print(f"\n=== Searching for: '{args.query}' ===\n")
        similar = formatter.find_similar_questions(args.query, top_k=args.top_k)

        for i, result in enumerate(similar, 1):
            print(f"{i}. [Similarity: {result['similarity']:.2f}] Q#{result['id']}")
            print(f"   {result['instruction']}\n")

    elif args.command == 'validate':
        if not args.answer_file:
            print("Error: --answer-file required for validate command")
            sys.exit(1)

        with open(args.answer_file) as f:
            answers = json.load(f)

        if isinstance(answers, dict):
            answers = [answers]

        print(f"\n=== Validating {len(answers)} Answers ===\n")
        for i, answer in enumerate(answers, 1):
            is_valid, issues = formatter.validate_answer_format(answer)
            status = "✓ Valid" if is_valid else "✗ Invalid"
            print(f"{i}. {status}")
            if issues:
                for issue in issues:
                    print(f"   - {issue}")
            print()
