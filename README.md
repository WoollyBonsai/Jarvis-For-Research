# Jarvis-For-Research: Autonomous Research Orchestrator (ARO)

Created on: 2026-06-27 22:12:54+05:30

## Overview
A modular, containerized CLI application acting as a high-fidelity, autonomous research orchestrator. The "Brain" breaks down complex research objectives into granular sub-tasks, executes them through a modular toolset (Playwright, BS4, Firecrawl), synthesizes information, and generates structured outputs.

## Architecture & Features
- **Loop Orchestration:** Persistent state loop evaluating results and iterating over a DAG of tasks.
- **Memory Management:** Vector database (ChromaDB) for RAG and context management.
- **Execution Levels:** `depth_level` parameter (1: Summary, 2: Deep Dive, 3: Forensic).
- **Model Agnostic:** Supports OpenAI, Anthropic, Gemini (via API keys) and Local models (via Ollama) using `litellm`.
- **Dockerized:** Fully containerized for independent scraping/processing workers.

## Setup & Running

1. **Configure Environment**
   Copy `.env.example` to `.env` and fill in your API keys (or ensure Ollama is running).
   ```bash
   cp .env.example .env
   ```

2. **Run via Docker Compose**
   ```bash
   # Start ChromaDB service
   docker-compose up -d chromadb
   
   # Run the CLI app
   docker-compose run --rm aro-cli research "Your research objective here" --depth 2 --model ollama
   ```

3. **Output Files**
   Results are saved into the `/workspace` directory:
   - `research_summary.md`
   - `raw_data.csv`
