# 📝 AI-Powered Note Digitizer

A web-based application that digitizes handwritten notes using Google's Gemini 1.5 Pro, supporting multilingual content (Japanese, English, Portuguese) and automatic mathematical notation conversion to LaTeX and executable Python code.

## Features

- **Multilingual OCR**: Automatically recognizes and transcribes Japanese, English, and Portuguese text
- **Math-Aware**: Converts handwritten mathematical expressions to LaTeX notation
- **Semantic Search**: Search your digitized notes using natural language queries (powered by ChromaDB and OpenAI embeddings)
- **Code Generation**: Automatically convert LaTeX math to executable Python code
- **Watch Folder**: Automatically process new images dropped into an inbox folder
- **Web Interface**: User-friendly Streamlit interface with upload, search, and math code generation tabs

## Technology Stack

- **Language**: Python 3.10+
- **Frontend**: Streamlit
- **AI Models**:
  - Gemini 1.5 Pro (OCR/Vision)
  - GPT-4 (Optional fallback)
  - text-embedding-3-small (OpenAI Embeddings)
- **Vector Database**: ChromaDB (Local persistent storage)
- **File Monitoring**: Watchdog
- **Scientific Computing**: NumPy, SciPy, Matplotlib

## Installation

### Prerequisites

- Python 3.10 or higher
- API Keys:
  - Google Gemini API Key ([Get it here](https://makersuite.google.com/app/apikey))
  - OpenAI API Key ([Get it here](https://platform.openai.com/api-keys))

### Setup

1. **Clone the repository**
   ```bash
   cd handwritten-digitizer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Keys**
   ```bash
   cp .env.template .env
   ```
   Edit `.env` and add your API keys:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

The app will open in your browser at `http://localhost:8501`

## Usage

### 1. Upload & Convert

- Navigate to the "Upload" tab
- Drag and drop or browse for a handwritten note image (JPG, PNG, WebP)
- Optionally add custom instructions
- Click "Convert to Markdown"
- View the digitized note and download as Markdown

### 2. Semantic Search

- Navigate to the "Search" tab
- Enter a natural language query (supports JP/EN/PT)
- Adjust the number of results
- Click "Search" to find similar notes
- View results with similarity scores

### 3. Math Code Generation

- Navigate to the "Math Code" tab
- Choose input method:
  - **Enter LaTeX**: Type LaTeX directly
  - **Extract from Note**: Select from previously digitized notes
- Click "Generate Code" to convert LaTeX to Python
- Click "Run Code" to execute the generated code
- Download the generated code

### 4. Watch Folder (Automation)

- In the sidebar, click "Start Watcher"
- Drop images into `./data/inbox/`
- Images are automatically:
  1. Converted to Markdown
  2. Indexed for search
  3. Moved to `./data/archive/`

## Project Structure

```
handwritten-digitizer/
├── app.py                  # Main Streamlit application
├── config.yaml             # Configuration settings
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not in git)
├── core/
│   ├── converter.py        # Gemini OCR wrapper
│   ├── indexer.py          # ChromaDB semantic search
│   ├── code_gen.py         # LaTeX to Python converter
│   └── watcher.py          # File system monitoring
├── utils/
│   └── prompt_templates.py # AI prompt templates
├── data/
│   ├── inbox/              # Watch folder for new images
│   ├── archive/            # Processed images
│   └── database/           # ChromaDB storage
└── workflows/              # Automation scripts
```

## Configuration

Edit `config.yaml` to customize:

- **Models**: Change AI models
- **Paths**: Modify folder locations
- **Languages**: Add/remove supported languages
- **Features**: Enable/disable features
- **Processing**: Adjust image size limits, batch size
- **Search**: Configure top_k results, similarity threshold
- **Code Generation**: Set sandbox mode, timeout

## CLI Tools

Each core module can be run standalone for testing:

### Test Image Conversion
```bash
cd handwritten-digitizer
python core/converter.py path/to/image.jpg
```

### Test Indexing
```bash
python core/indexer.py
```

### Test Code Generation
```bash
python core/code_gen.py
```

### Run Watch Folder Service
```bash
python core/watcher.py
```

## Examples

### Example Input (Handwritten Note)
![Handwritten calculus note]

### Example Output (Markdown)
```markdown
# 微分方程式 (Differential Equations)

The differential equation:

$$\frac{dy}{dx} = 2x$$

<!-- Function: dy/dx = 2x -->

Solution by integration:

$$y = x^2 + C$$
```

### Example Generated Code
```python
import numpy as np
from scipy import integrate

def solve_differential_equation(x):
    """Solve dy/dx = 2x"""
    return x**2

# Test
x = np.linspace(0, 5, 100)
y = solve_differential_equation(x)

print(f"At x=5: y={solve_differential_equation(5)}")
```

## Troubleshooting

### API Key Issues
- Ensure API keys are correctly set in `.env`
- Verify keys are valid and have sufficient quota
- Check that `.env` is in the same directory as `app.py`

### ChromaDB Errors
- Delete `./data/database/` and restart to rebuild index
- Ensure sufficient disk space

### Watch Folder Not Working
- Check folder permissions for `./data/inbox/` and `./data/archive/`
- Ensure Watchdog is installed: `pip install watchdog`

### Streamlit Issues
- Clear cache: Click "C" then "Clear cache" in Streamlit
- Restart: `Ctrl+C` then `streamlit run app.py`

## Advanced Features

### Batch Processing
```python
from core.converter import DigitalNote
from core.indexer import NoteIndexer

converter = DigitalNote()
indexer = NoteIndexer()

image_paths = ["img1.jpg", "img2.jpg", "img3.jpg"]
results = converter.convert_batch(image_paths)

for result in results:
    if result['metadata']['success']:
        indexer.add_note(result['markdown'], result['metadata'])
```

### Custom Prompts
Edit `utils/prompt_templates.py` to customize AI behavior:
- `CONVERTER_SYSTEM_PROMPT`: Modify OCR instructions
- `CODE_GENERATION_PROMPT`: Adjust code generation style

## Contributing

This is an implementation based on the Master Implementation Plan. Feel free to extend with:
- Additional language support
- More math libraries (SymPy, etc.)
- Export formats (PDF, LaTeX, etc.)
- Cloud storage integration
- Collaborative features

## License

See LICENSE file for details.

## Acknowledgments

- Google Gemini API for vision capabilities
- OpenAI for embeddings
- ChromaDB team for vector database
- Streamlit for the amazing web framework
