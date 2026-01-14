"""
LaTeX to Python code generator using Gemini.
"""

import os
import re
from typing import List, Dict, Any, Optional
import yaml
from dotenv import load_dotenv
import google.generativeai as genai

from utils.prompt_templates import CODE_GENERATION_PROMPT


class MathCodeGenerator:
    """Converts LaTeX mathematical expressions to executable Python code."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the code generator."""
        load_dotenv()

        # Load configuration
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Configure Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        genai.configure(api_key=api_key)

        # Initialize model
        model_name = self.config['models']['gemini_vision']
        self.model = genai.GenerativeModel(
            model_name=model_name,
            generation_config={
                "temperature": 0.2,  # Lower temperature for code generation
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 4096,
            }
        )

        self.sandbox_mode = self.config['code_generation']['sandbox_mode']
        self.timeout = self.config['code_generation']['timeout_seconds']

    def extract_latex_blocks(self, markdown_text: str) -> List[Dict[str, str]]:
        """
        Extract LaTeX math blocks from Markdown text.

        Returns:
            List of dictionaries with 'type' (inline/display) and 'content'
        """
        latex_blocks = []

        # Extract display math ($$...$$)
        display_pattern = r'\$\$(.*?)\$\$'
        for match in re.finditer(display_pattern, markdown_text, re.DOTALL):
            latex_blocks.append({
                'type': 'display',
                'content': match.group(1).strip(),
                'raw': match.group(0)
            })

        # Extract inline math ($...$) - but not display math
        inline_pattern = r'(?<!\$)\$(?!\$)(.*?)(?<!\$)\$(?!\$)'
        for match in re.finditer(inline_pattern, markdown_text):
            latex_blocks.append({
                'type': 'inline',
                'content': match.group(1).strip(),
                'raw': match.group(0)
            })

        return latex_blocks

    def latex_to_code(self, latex_expression: str) -> Dict[str, Any]:
        """
        Convert a LaTeX expression to Python code.

        Args:
            latex_expression: The LaTeX string to convert

        Returns:
            Dictionary with 'code', 'explanation', and 'success' status
        """
        if not latex_expression or not latex_expression.strip():
            return {
                'success': False,
                'error': 'Empty LaTeX expression',
                'code': ''
            }

        # Prepare prompt
        prompt = CODE_GENERATION_PROMPT + f"\n\nInput: {latex_expression}\n\nOutput:"

        try:
            # Generate code
            response = self.model.generate_content(prompt)
            generated_text = response.text

            # Extract code from markdown code blocks if present
            code_match = re.search(r'```python\n(.*?)```', generated_text, re.DOTALL)
            if code_match:
                code = code_match.group(1).strip()
            else:
                # If no markdown code block, use the entire response
                code = generated_text.strip()

            return {
                'success': True,
                'code': code,
                'latex': latex_expression,
                'explanation': self._generate_explanation(latex_expression)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'code': '',
                'latex': latex_expression
            }

    def _generate_explanation(self, latex: str) -> str:
        """Generate a brief explanation of the LaTeX expression."""
        # Simple heuristics for common patterns
        if r'\int' in latex:
            return "Integration"
        elif r'\frac{d' in latex:
            return "Differentiation"
        elif r'\sum' in latex:
            return "Summation"
        elif r'\lim' in latex:
            return "Limit"
        elif '=' in latex and ('(' in latex or 'x' in latex or 'y' in latex):
            return "Function definition"
        else:
            return "Mathematical expression"

    def process_markdown(self, markdown_text: str) -> List[Dict[str, Any]]:
        """
        Extract all LaTeX from Markdown and generate code for each.

        Args:
            markdown_text: Markdown text containing LaTeX

        Returns:
            List of code generation results
        """
        latex_blocks = self.extract_latex_blocks(markdown_text)
        results = []

        for block in latex_blocks:
            result = self.latex_to_code(block['content'])
            result['type'] = block['type']
            result['raw'] = block['raw']
            results.append(result)

        return results

    def execute_code_safely(self, code: str) -> Dict[str, Any]:
        """
        Execute generated Python code in a controlled environment.

        Args:
            code: Python code to execute

        Returns:
            Dictionary with execution results
        """
        if not self.sandbox_mode:
            return {
                'success': False,
                'error': 'Sandbox mode is disabled in config'
            }

        # Prepare safe namespace
        import numpy as np
        from scipy import integrate, special, optimize
        import matplotlib
        matplotlib.use('Agg')  # Non-interactive backend
        import matplotlib.pyplot as plt
        from io import StringIO
        import sys

        safe_namespace = {
            'np': np,
            'integrate': integrate,
            'special': special,
            'optimize': optimize,
            'plt': plt,
            '__builtins__': __builtins__
        }

        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()

        try:
            # Execute code
            exec(code, safe_namespace)

            # Get output
            output = captured_output.getvalue()

            return {
                'success': True,
                'output': output,
                'namespace': {k: v for k, v in safe_namespace.items()
                             if not k.startswith('_') and k not in ['np', 'integrate', 'special', 'optimize', 'plt']}
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }

        finally:
            sys.stdout = old_stdout


def main():
    """Test the code generator."""
    generator = MathCodeGenerator()

    # Test cases
    test_cases = [
        r"\int_0^\pi \sin(x) dx",
        r"\frac{d}{dx}(x^2)",
        r"f(x) = x^2 + 3x + 5",
        r"\sum_{n=1}^{10} n^2"
    ]

    print("=" * 80)
    print("LaTeX to Python Code Generator - Test Cases")
    print("=" * 80)

    for latex in test_cases:
        print(f"\nLaTeX: {latex}")
        print("-" * 80)

        result = generator.latex_to_code(latex)

        if result['success']:
            print("Generated Code:")
            print(result['code'])
            print(f"\nExplanation: {result['explanation']}")

            # Try to execute
            print("\nExecuting code...")
            exec_result = generator.execute_code_safely(result['code'])

            if exec_result['success']:
                print("Execution successful!")
                if exec_result['output']:
                    print("Output:")
                    print(exec_result['output'])
            else:
                print(f"Execution failed: {exec_result['error']}")
        else:
            print(f"Code generation failed: {result['error']}")

        print("=" * 80)


if __name__ == "__main__":
    main()
