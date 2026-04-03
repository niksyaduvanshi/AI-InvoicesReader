import os
import json
import time
import fitz  # PyMuPDF
from google import genai
from dotenv import load_dotenv


# Load Environment
load_dotenv()
# New 2026 SDK Client initialization
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_text(file_path):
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
    print(f"Skipping: {file_path}")
    return None

def process_with_llm(doc_text, filename):
    prompt = f"""
    Analyze document: {filename}
    Extract fields as JSON. If missing, use null.
    - If Invoice: vendor_name, date, total_amount, line_items.
    - If Contract: parties, start_date, end_date.
    Include a 2-4 sentence summary.
    
    Text: {doc_text}
    """
    
    # Updated 2026 SDK call
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=prompt,
        config={
            'response_mime_type': 'application/json', # Forces JSON output
        }
    )
    return json.loads(response.text)

def main():
    docs_dir = "./docs"
    output_dir = "./output"
    results = []
    failed_files = [] 
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    if not os.path.exists(docs_dir):
        print(f"Error: {docs_dir} folder not found!")
        return

    files = [f for f in os.listdir(docs_dir) if not f.startswith('.')]
    
    if not files:
        print("No documents found in the /docs folder.")
        return

    print(f"--- Starting Sequential Pipeline: {len(files)} files found ---\n")
    
    # Start the timer to measure sequential performance [cite: 53]
    start_time = time.time()

    for filename in files:
        print(f"Processing: {filename}...")
        path = os.path.join(docs_dir, filename)
        
        try:
            text = extract_text(path)
            
            if text:
                data = process_with_llm(text, filename)
                results.append(data)
            else:
                print(f"Skipped {filename}: Empty document or unsupported type.") # [cite: 32]
                failed_files.append({"file": filename, "reason": "Empty/Unsupported"})
                
        except Exception as e:
            print(f"Failed {filename}: {e}") # [cite: 30, 34]
            failed_files.append({"file": filename, "reason": str(e)})

    # End the timer
    end_time = time.time()
    total_duration = end_time - start_time

    # Write final structured output [cite: 23, 24]
    with open(os.path.join(output_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=4)
    
    # Final summary for Error Visibility [cite: 36]
    print("\n" + "="*30)
    print("PIPELINE SUMMARY")
    print(f"Total files detected: {len(files)}")
    print(f"Successfully processed: {len(results)}")
    print(f"Failed/Skipped: {len(failed_files)}")
    print(f"Total Time Taken: {total_duration:.2f} seconds") # [cite: 53]
    
    if failed_files:
        print("\nFailure Details:")
        for fail in failed_files:
            print(f"- {fail['file']}: {fail['reason']}")
    print("="*30)

if __name__ == "__main__":
    main()