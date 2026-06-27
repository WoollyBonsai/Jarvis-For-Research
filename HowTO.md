# How-To Guide: Autonomous Research Orchestrator (ARO)

Welcome to the detailed guide for installing, configuring, and using the ARO. This guide covers how to set up your environment, manage gated portal cookies, and launch the various user interfaces.

## 1. Installation & Environment Setup

1. **Clone the Repository**
   Ensure you have the code locally and navigate into the `Jarvis-For-Research` directory.

2. **Configure API Keys**
   Copy the `.env.example` file to create your own `.env` file:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and add your required keys. If you are using local models (like `llama3` or `mistral-nemo`), ensure Ollama is running and your `OLLAMA_API_BASE` is correctly pointed (e.g., `http://host.docker.internal:11434` for Docker to host communication). If you are using Firecrawl, add your `FIRECRAWL_API_KEY`.

3. **Start the Memory Subsystem (ChromaDB)**
   ARO uses ChromaDB for deep context vector storage. You must start it before running your orchestrator:
   ```bash
   docker-compose up -d chromadb
   ```

## 2. Scraping Gated & Authenticated Portals (Cookies)
To scrape sites that require a login (e.g., academic portals, bank accounts, private forums):
1. Use a browser extension (like "EditThisCookie") to export your active session cookies in JSON format.
2. Save the output as a file named `cookies.json` in the root of this project.
3. ARO will automatically detect `cookies.json` and inject them into Playwright and standard requests to bypass login walls. *(Note: This file is ignored by git for your security).*

## 3. Usage Interfaces

ARO provides three different ways to interact with the system, depending on your preference.

### Option A: The Premium Web UI
A sleek, glassmorphism dark-mode web application for full visual control.
1. Start the web profile via Docker:
   ```bash
   docker-compose --profile web up
   ```
2. Open your browser and navigate to `http://localhost:8080`.
3. Use the left sidebar to tweak Model, Depth, and Verbosity. Use the terminal input box at the bottom to dispatch tasks.

### Option B: The Interactive CLI
A persistent terminal loop similar to modern CLI chatbot tools. Great for staying in the terminal without constantly typing docker commands.
1. Launch the interactive prompt:
   ```bash
   docker-compose run --rm aro-cli interactive
   ```
2. You will be greeted by the `ARO>` prompt.
3. Type `/help` to see available settings (e.g., `/set depth 2`, `/set model gemini`), or just type your research prompt to begin.

### Option C: Single-Shot CLI Command
Best for automated scripts or running a single background task.
1. Execute the `research` command directly:
   ```bash
   docker-compose run --rm aro-cli research "Analyze the latest trends in quantum computing" --depth 2 --model ollama --verbosity FULL
   ```

## 4. Output Data
No matter which interface you use, the final outputs are always saved securely to your local machine:
- **`workspace/research_summary.md`**: The final synthesized markdown report.
- **`workspace/raw_data.csv`**: A raw dump of the steps taken and the data scraped.
