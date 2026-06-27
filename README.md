# Jarvis-For-Research: Autonomous Research Orchestrator (ARO)

Created on: 2026-06-27 22:12:54+05:30

## Overview
A modular, containerized CLI application acting as a high-fidelity, autonomous research orchestrator. The "Brain" breaks down complex research objectives into granular sub-tasks, executes them through a modular toolset (Playwright, BS4, Firecrawl), synthesizes information, and generates structured outputs.

## Architecture & Features
- **Loop Orchestration:** Persistent state loop evaluating results and iterating over a DAG of tasks.
- **Memory Management:** Vector database (ChromaDB) for RAG and context management.
- **Execution Levels:** `depth_level` parameter (1: Summary, 2: Deep Dive, 3: Forensic).
- **Model Agnostic:** Supports OpenAI, Anthropic, Gemini (via API keys) and Local models (via Ollama) using `litellm`.
- **Session Persistence:** Cookie injection for authenticated scraping.
- **Multiple UIs:** Includes a Single-Shot CLI, an Interactive Terminal Loop, and a premium Glassmorphism Web UI.
- **Dockerized:** Fully containerized architecture.

## Getting Started

Please see the [HowTO.md](./HowTO.md) file for complete, step-by-step instructions on:
- Configuring API keys and local models.
- Starting the ChromaDB vector storage.
- Using the Web UI or Interactive CLI.
- Setting up authenticated session cookies for gated portals.
