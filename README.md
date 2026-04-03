# AI Document Processing Pipeline
### Domain: AI / Automation | Timeline: 24 Hours | [cite_start]Developer: Nikhil [cite: 3]

## 📌 Project Overview
[cite_start]This project is an end-to-end automated pipeline designed to replace manual data entry workflows[cite: 6]. [cite_start]It monitors a document folder, extracts structured data from various document types (Invoices/Contracts) using a Generative AI model, and produces machine-readable JSON outputs[cite: 5, 24].

## 🏗️ Architecture
[cite_start]The system is built with a modular "Separation of Concerns" approach to ensure maintainability[cite: 36]:
1.  [cite_start]**Text Extraction:** Utilizes `PyMuPDF` (fitz) for high-speed digital PDF parsing[cite: 42].
2.  [cite_start]**Orchestration:** Powered by the **Google GenAI SDK** using the `gemini-2.5-flash` model[cite: 38].
3.  [cite_start]**Data Structuring:** Uses LLM-native JSON mode to ensure 100% parseable output with `null` handling for missing fields[cite: 27, 30].

## 🚀 Versions & Performance (Bonus Features)
[cite_start]I have provided two entry points to demonstrate scalability and optimization[cite: 51]:
* [cite_start]**`main.py` (Sequential):** Processes files one by one[cite: 53]. [cite_start]Ideal for stability and low-resource environments[cite: 40].
* [cite_start]**`run.py` (Concurrent):** Uses `asyncio` to fire multiple API requests simultaneously[cite: 52]. [cite_start]This is a **Bonus Feature** implemented for batch processing optimization[cite: 53].

### 📊 Performance Benchmark (3 Documents)
| Script | Method | Total Time |
| :--- | :--- | :--- |
| `main.py` | Sequential | **19.72s** |
| `run.py` | Concurrent | **23.72s** |

> **Technical Tradeoff Note:** During testing with small batches (3 files), the concurrent version showed a slight overhead compared to the sequential version due to `asyncio` loop initialization and API request synchronization. [cite_start]However, this architecture is designed to provide significant speedup as the volume scales to 10+ documents[cite: 53, 90].

## 🛠️ Setup Instructions

### 1. Prerequisites: Generate API Key
To use this pipeline, you must have a valid **Google Gemini API Key**:
1.  Go to [Google AI Studio](https://aistudio.google.com/).
2.  Sign in with your Google account.
3.  Click on **"Get API Key"** in the sidebar.
4.  Copy your key for the next step.

### 2. Environment Setup
1.  **Clone/Download** the project folder.
2.  **Create a Virtual Environment:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install Dependencies:**
    ```bash
    pip install -r requirement.txt
    ```

### 3. API Configuration
[cite_start]Create a `.env` file in the root directory (referencing `.env.example` [cite: 43]) and add your key:
`GEMINI_API_KEY=your_actual_key_here`

### 4. Run the Pipeline
* **For standard processing:** `python main.py`
* **For high-volume (Async) processing:** `python run.py`

## ✅ Core Requirements Met
* [cite_start]**Multi-format Support:** Handles `.pdf` and `.txt` files; skips unsupported types with logging[cite: 9].
* [cite_start]**Document Type Detection:** Automatically distinguishes between Invoices and Contracts to apply specific schemas[cite: 54].
* [cite_start]**Error Visibility:** Final summary logs successful vs. failed files with specific reasons[cite: 36].
* [cite_start]**Graceful Failures:** Uses `null` for missing fields and does not crash on corrupt or empty documents[cite: 29, 30, 31].

## 📂 Folder Structure
* [cite_start]**`/docs`**: Input folder for sample documents[cite: 11, 81].
* [cite_start]**`/output`**: Structured JSON results[cite: 24].
* **`main.py`**: Core sequential pipeline.
* **`run.py`**: Optimized concurrent pipeline (Bonus).
* [cite_start]**`.env.example`**: Template for environment variables[cite: 84].
* **`requirement.txt`**: List of required Python libraries.