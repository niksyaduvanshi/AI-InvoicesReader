import os
import json
import asyncio
import time
import sys
import logging
import fitz  # PyMuPDF
from google import genai
from dotenv import load_dotenv

# Configure basic logging for error tracking
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

load_dotenv()

# Initialize Client
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
    client = genai.Client(api_key=api_key)
except Exception as e:
    print(f"Initialization Error: {e}")
    sys.exit(1)

def extract_text(file_path):
    """Extracts text from PDF or TXT files with basic error handling."""
    try:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".txt":
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        elif ext == ".pdf":
            text = ""
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
            return text
    except Exception as e:
        logging.error(f"Could not read file {file_path}: {e}")
    return None

async def process_file_async(filename, docs_dir):
    """Handles logic for a single file, catching local exceptions."""
    path = os.path.join(docs_dir, filename)
    
    # 1. Extraction Phase
    try:
        text = await asyncio.to_thread(extract_text, path)
        if not text or not text.strip():
            return None, "Empty or unsupported file content"
    except Exception as e:
        return None, f"Extraction failed: {str(e)}"

    # 2. LLM Phase
    prompt = f"Analyze doc: {filename}. Extract fields as JSON. If missing, use null. Text: {text}"
    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.5-flash",
            contents=prompt,
            config={'response_mime_type': 'application/json'}
        )
        
        # Validate JSON integrity
        return json.loads(response.text), None
        
    except json.JSONDecodeError:
        return None, "LLM returned invalid JSON"
    except Exception as e:
        # Handle API errors (like Rate Limits or Network issues)
        error_msg = str(e)
        if "429" in error_msg:
            return None, "API Rate Limit Exceeded"
        return None, f"API Error: {error_msg}"

async def main():
    docs_dir = "./docs"
    output_dir = "./output"
    
    try:
        # Preparation Phase
        os.makedirs(output_dir, exist_ok=True)

        if not os.path.exists(docs_dir):
            print(f"Error: Directory '{docs_dir}' not found.")
            return

        files = [f for f in os.listdir(docs_dir) if not f.startswith('.')]
        if not files:
            print("No documents found to process.")
            return

        print(f"--- Starting Concurrent Pipeline: {len(files)} files ---\n")
        start_time = time.time()

        # Execution Phase: Run all files concurrently
        tasks = [process_file_async(f, docs_dir) for f in files]
        results_with_errors = await asyncio.gather(*tasks)

        # Post-Processing Phase
        final_results = []
        failed_files = []
        for i, (data, error) in enumerate(results_with_errors):
            if data:
                final_results.append(data)
            else:
                failed_files.append({"file": files[i], "reason": error})

        # Save Results
        output_path = os.path.join(output_dir, "results.json")
        with open(output_path, "w") as f:
            json.dump(final_results, f, indent=4)

        # Final Summary
        end_time = time.time()
        print("\n" + "="*30)
        print("PIPELINE SUMMARY")
        print(f"Successfully Processed: {len(final_results)}")
        print(f"Failed/Skipped:        {len(failed_files)}")
        print(f"Total Time:            {end_time - start_time:.2f} seconds")
        
        if failed_files:
            print("\nFailure Details:")
            for fail in failed_files:
                print(f"- {fail['file']}: {fail['reason']}")
        print("="*30)

    except PermissionError:
        print("Critical Error: Permission denied writing to output directory.")
    except Exception as e:
        print(f"A critical unexpected error occurred: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nProcess interrupted by user. Exiting...")
        sys.exit(0)