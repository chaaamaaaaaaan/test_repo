"""
Streamlit Web Interface for AI-Powered Note Digitizer

Multilingual (JP/EN/PT) handwritten note digitization with semantic search
and automatic math code generation.
"""

import os
import sys
from pathlib import Path
import tempfile
import yaml
from datetime import datetime

import streamlit as st
from PIL import Image

# Add core modules to path
sys.path.append(str(Path(__file__).parent))

from core.converter import DigitalNote
from core.indexer import NoteIndexer
from core.code_gen import MathCodeGenerator
from core.watcher import FolderWatcher


# Page configuration
st.set_page_config(
    page_title="AI Note Digitizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def load_config():
    """Load configuration from YAML."""
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@st.cache_resource
def initialize_components():
    """Initialize all core components."""
    try:
        config_path = str(Path(__file__).parent / "config.yaml")
        converter = DigitalNote(config_path)
        indexer = NoteIndexer(config_path)
        code_gen = MathCodeGenerator(config_path)
        watcher = FolderWatcher(config_path)
        return converter, indexer, code_gen, watcher, None
    except Exception as e:
        return None, None, None, None, str(e)


def check_api_keys():
    """Check if required API keys are present."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    missing = []
    if not gemini_key:
        missing.append("GEMINI_API_KEY")
    if not openai_key:
        missing.append("OPENAI_API_KEY")

    return missing


def render_sidebar():
    """Render sidebar with settings and stats."""
    st.sidebar.title("⚙️ Settings")

    config = load_config()

    # Display current model
    st.sidebar.info(f"**Model:** {config['models']['gemini_vision']}")
    st.sidebar.info(f"**Embeddings:** {config['models']['embedding']}")

    # Languages supported
    st.sidebar.markdown("**Languages:**")
    for lang in config['languages']:
        st.sidebar.markdown(f"- {lang}")

    st.sidebar.markdown("---")

    # Database stats
    st.sidebar.subheader("📊 Database Stats")
    if st.session_state.indexer:
        stats = st.session_state.indexer.get_stats()
        st.sidebar.metric("Total Notes", stats.get('total_notes', 0))

    # Re-index button
    if st.sidebar.button("🔄 Rebuild Index", help="Clear and rebuild the database"):
        if st.session_state.indexer:
            with st.spinner("Rebuilding index..."):
                st.session_state.indexer.rebuild_index()
            st.sidebar.success("Index rebuilt!")
            st.rerun()

    st.sidebar.markdown("---")

    # Watcher status
    st.sidebar.subheader("👁️ Watch Folder")
    watcher_status = st.session_state.get('watcher_running', False)

    if watcher_status:
        st.sidebar.success("Running")
        if st.sidebar.button("Stop Watcher"):
            st.session_state.watcher.stop()
            st.session_state.watcher_running = False
            st.rerun()
    else:
        st.sidebar.info("Stopped")
        if st.sidebar.button("Start Watcher"):
            try:
                st.session_state.watcher.start()
                st.session_state.watcher_running = True
                st.sidebar.success("Watcher started!")
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"Failed to start: {e}")

    # Show inbox path
    inbox_path = config['paths']['inbox']
    st.sidebar.caption(f"📁 Inbox: `{inbox_path}`")


def render_upload_tab():
    """Render the upload and convert tab."""
    st.header("📤 Upload & Convert")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Upload Image")

        uploaded_file = st.file_uploader(
            "Drop your handwritten note here",
            type=['jpg', 'jpeg', 'png', 'webp'],
            help="Supported formats: JPG, PNG, WebP"
        )

        if uploaded_file:
            # Display preview
            image = Image.open(uploaded_file)
            st.image(image, caption="Preview", use_container_width=True)

            # Additional instructions
            additional_instructions = st.text_area(
                "Additional Instructions (Optional)",
                placeholder="e.g., Focus on equations, Ignore margin notes, etc.",
                height=100
            )

            # Convert button
            if st.button("🔄 Convert to Markdown", type="primary", use_container_width=True):
                if st.session_state.converter:
                    with st.spinner("Converting... This may take a few seconds..."):
                        # Save uploaded file temporarily
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp:
                            tmp.write(uploaded_file.getvalue())
                            tmp_path = tmp.name

                        try:
                            # Convert
                            result = st.session_state.converter.convert_image(
                                tmp_path,
                                additional_instructions=additional_instructions
                            )

                            # Store in session state
                            st.session_state.last_result = result

                            # Index the note
                            if result['metadata']['success']:
                                markdown = result['markdown']
                                metadata = result['metadata']
                                doc_id = st.session_state.indexer.add_note(markdown, metadata)
                                st.session_state.last_doc_id = doc_id
                                st.success(f"✓ Converted and indexed! (ID: {doc_id})")
                            else:
                                st.error(f"Conversion failed: {result['metadata'].get('error')}")

                        finally:
                            # Clean up temp file
                            os.unlink(tmp_path)

                        st.rerun()

    with col2:
        st.subheader("Converted Markdown")

        if 'last_result' in st.session_state:
            result = st.session_state.last_result

            if result['metadata']['success']:
                markdown = result['markdown']

                # Display markdown
                st.markdown("**Result:**")
                st.markdown(markdown)

                # Download button
                st.download_button(
                    "📥 Download Markdown",
                    data=markdown,
                    file_name=f"note_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )

                # Display metadata
                with st.expander("📋 Metadata"):
                    for key, value in result['metadata'].items():
                        st.text(f"{key}: {value}")

            else:
                st.error("Conversion failed. Please try again.")
        else:
            st.info("Upload an image and click 'Convert' to see results here.")


def render_search_tab():
    """Render the semantic search tab."""
    st.header("🔍 Semantic Search")

    # Search bar
    query = st.text_input(
        "Search your notes",
        placeholder="e.g., differential equations, calculus derivatives, 微分方程式...",
        help="Supports multilingual search (JP/EN/PT)"
    )

    col1, col2 = st.columns([3, 1])
    with col1:
        top_k = st.slider("Number of results", min_value=1, max_value=20, value=5)
    with col2:
        if st.button("🔍 Search", type="primary", use_container_width=True):
            st.session_state.search_query = query
            st.session_state.search_top_k = top_k

    # Display results
    if st.session_state.get('search_query'):
        query = st.session_state.search_query
        top_k = st.session_state.get('search_top_k', 5)

        with st.spinner("Searching..."):
            results = st.session_state.indexer.search_notes(query, top_k=top_k)

        if results:
            st.success(f"Found {len(results)} result(s)")

            for i, result in enumerate(results):
                with st.container():
                    st.markdown(f"### Result {i+1}")

                    col1, col2 = st.columns([3, 1])

                    with col1:
                        # Display preview
                        preview = result['metadata'].get('preview', result['content'][:200])
                        st.markdown(f"**Preview:** {preview}")

                    with col2:
                        st.metric("Similarity", f"{result['similarity']:.2%}")

                    # Expandable full content
                    with st.expander("📄 Full Content"):
                        st.markdown(result['content'])

                    # Metadata
                    with st.expander("ℹ️ Metadata"):
                        for key, value in result['metadata'].items():
                            if key != 'preview':
                                st.text(f"{key}: {value}")

                    st.markdown("---")
        else:
            st.warning("No results found. Try a different query or check your similarity threshold in config.")


def render_math_tab():
    """Render the live math code generation tab."""
    st.header("🧮 Live Math Code Generator")

    st.markdown("""
    Convert LaTeX math expressions to executable Python code.
    """)

    # Input method selection
    input_method = st.radio(
        "Input Method",
        ["Enter LaTeX", "Extract from Note"],
        horizontal=True
    )

    latex_input = ""

    if input_method == "Enter LaTeX":
        latex_input = st.text_area(
            "LaTeX Expression",
            placeholder=r"e.g., \int_0^\pi \sin(x) dx",
            height=100,
            help="Enter LaTeX math notation"
        )

    else:  # Extract from Note
        # Get list of notes
        all_notes = st.session_state.indexer.get_all_notes()

        if all_notes:
            note_options = {
                f"{note['id']}: {note['metadata'].get('preview', 'No preview')[:50]}...": note
                for note in all_notes
            }

            selected_note_key = st.selectbox("Select Note", list(note_options.keys()))
            selected_note = note_options[selected_note_key]

            # Extract LaTeX blocks
            latex_blocks = st.session_state.code_gen.extract_latex_blocks(selected_note['content'])

            if latex_blocks:
                latex_options = [f"{block['type']}: {block['content'][:50]}..." for block in latex_blocks]
                selected_latex_idx = st.selectbox("Select LaTeX Block", range(len(latex_options)), format_func=lambda x: latex_options[x])
                latex_input = latex_blocks[selected_latex_idx]['content']

                st.info(f"Selected: `{latex_input}`")
            else:
                st.warning("No LaTeX blocks found in this note.")
        else:
            st.info("No notes in database yet. Upload and convert a note first.")

    # Generate code button
    if st.button("⚡ Generate Code", type="primary", disabled=not latex_input):
        with st.spinner("Generating code..."):
            result = st.session_state.code_gen.latex_to_code(latex_input)

            if result['success']:
                st.success("✓ Code generated successfully!")

                # Display LaTeX
                st.markdown("**LaTeX Expression:**")
                st.latex(latex_input)

                # Display code
                st.markdown("**Generated Python Code:**")
                st.code(result['code'], language='python')

                # Execute code
                st.markdown("**Execution:**")
                if st.button("▶️ Run Code"):
                    with st.spinner("Executing..."):
                        exec_result = st.session_state.code_gen.execute_code_safely(result['code'])

                        if exec_result['success']:
                            st.success("Execution successful!")

                            if exec_result['output']:
                                st.text("Output:")
                                st.code(exec_result['output'])

                            # Check for namespace results
                            if exec_result.get('namespace'):
                                st.markdown("**Variables:**")
                                for key, value in exec_result['namespace'].items():
                                    st.text(f"{key} = {value}")
                        else:
                            st.error(f"Execution failed: {exec_result['error']}")

                # Download code
                st.download_button(
                    "📥 Download Code",
                    data=result['code'],
                    file_name=f"math_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py",
                    mime="text/x-python"
                )
            else:
                st.error(f"Code generation failed: {result.get('error', 'Unknown error')}")


def main():
    """Main application entry point."""
    st.title("📝 AI-Powered Note Digitizer")
    st.markdown("*Multilingual (JP/EN/PT) • Math-Aware • Semantic Search*")

    # Check API keys
    missing_keys = check_api_keys()
    if missing_keys:
        st.error(f"Missing API keys: {', '.join(missing_keys)}")
        st.info("Please set them in your .env file")
        st.code("""
GEMINI_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
        """)
        st.stop()

    # Initialize components
    if 'initialized' not in st.session_state:
        with st.spinner("Initializing components..."):
            converter, indexer, code_gen, watcher, error = initialize_components()

            if error:
                st.error(f"Initialization failed: {error}")
                st.stop()

            st.session_state.converter = converter
            st.session_state.indexer = indexer
            st.session_state.code_gen = code_gen
            st.session_state.watcher = watcher
            st.session_state.watcher_running = False
            st.session_state.initialized = True

    # Render sidebar
    render_sidebar()

    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload", "🔍 Search", "🧮 Math Code"])

    with tab1:
        render_upload_tab()

    with tab2:
        render_search_tab()

    with tab3:
        render_math_tab()

    # Footer
    st.markdown("---")
    st.caption("Powered by Gemini 1.5 Pro • OpenAI Embeddings • ChromaDB")


if __name__ == "__main__":
    main()
