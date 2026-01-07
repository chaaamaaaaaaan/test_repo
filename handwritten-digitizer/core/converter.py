"""
Image to Markdown converter using Gemini Vision API.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
import google.generativeai as genai
from PIL import Image
import yaml
from dotenv import load_dotenv

from utils.prompt_templates import CONVERTER_SYSTEM_PROMPT


class DigitalNote:
    """Converts handwritten notes to structured Markdown using Gemini 1.5 Pro."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the converter with configuration and API keys."""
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
                "temperature": 0.4,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            }
        )

        self.supported_formats = self.config['processing']['supported_formats']
        self.max_size_mb = self.config['processing']['max_image_size_mb']

    def validate_image(self, image_path: str) -> bool:
        """Validate image file format and size."""
        path = Path(image_path)

        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Check format
        if path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"Unsupported format: {path.suffix}. Supported: {self.supported_formats}")

        # Check size
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > self.max_size_mb:
            raise ValueError(f"Image too large: {size_mb:.2f}MB (max: {self.max_size_mb}MB)")

        return True

    def convert_image(self, image_path: str, additional_instructions: str = "") -> Dict[str, Any]:
        """
        Convert a handwritten note image to structured Markdown.

        Args:
            image_path: Path to the image file
            additional_instructions: Optional custom instructions for this conversion

        Returns:
            Dictionary containing:
                - markdown: The converted Markdown text
                - metadata: Processing metadata (model, tokens, etc.)
        """
        # Validate input
        self.validate_image(image_path)

        # Load image
        image = Image.open(image_path)

        # Prepare prompt
        prompt = CONVERTER_SYSTEM_PROMPT
        if additional_instructions:
            prompt += f"\n\n**Additional Instructions:**\n{additional_instructions}"

        prompt += "\n\nPlease digitize the following handwritten note:"

        try:
            # Generate content
            response = self.model.generate_content([prompt, image])

            # Extract Markdown
            markdown_text = response.text

            # Prepare metadata
            metadata = {
                "model": self.config['models']['gemini_vision'],
                "source_image": str(Path(image_path).name),
                "image_size": Path(image_path).stat().st_size,
                "success": True,
                "languages": self.config['languages']
            }

            # Try to extract token usage if available
            try:
                if hasattr(response, 'usage_metadata'):
                    metadata['tokens'] = {
                        'prompt': response.usage_metadata.prompt_token_count,
                        'completion': response.usage_metadata.candidates_token_count,
                        'total': response.usage_metadata.total_token_count
                    }
            except:
                pass

            return {
                "markdown": markdown_text,
                "metadata": metadata
            }

        except Exception as e:
            return {
                "markdown": "",
                "metadata": {
                    "success": False,
                    "error": str(e)
                }
            }

    def convert_batch(self, image_paths: list[str]) -> list[Dict[str, Any]]:
        """Convert multiple images in batch."""
        results = []
        for image_path in image_paths:
            result = self.convert_image(image_path)
            results.append(result)
        return results


def main():
    """Test the converter."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python converter.py <image_path>")
        sys.exit(1)

    converter = DigitalNote()
    result = converter.convert_image(sys.argv[1])

    if result['metadata']['success']:
        print("=" * 80)
        print("CONVERTED MARKDOWN:")
        print("=" * 80)
        print(result['markdown'])
        print("\n" + "=" * 80)
        print("METADATA:")
        print("=" * 80)
        for key, value in result['metadata'].items():
            print(f"{key}: {value}")
    else:
        print(f"Error: {result['metadata']['error']}")


if __name__ == "__main__":
    main()
