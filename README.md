Project Nexus | Multilevel Autonomous Personal Agent

Project Nexus is a highly advanced, autonomous personal assistant engineered to execute complex digital workflows. Unlike standard chatbots that rely entirely on text APIs, Nexus is built with a multilevel routing architecture that allows it to physically interact with graphical user interfaces (GUIs), conduct deep-dive web research, and execute secure cloud code.

It bridges the gap between digital reasoning and physical execution.

Core Architecture & Multilevel Routing
Nexus operates on a directed graph architecture utilizing LangGraph. To optimize for both cost and execution speed, the system dynamically routes tasks to specific LLMs based on the required computational load:

The Manager/Router Node: Powered by high-speed, cost-effective models (e.g., gpt-4o-mini). It analyzes natural language requests, determines the required toolchain, and delegates tasks.

The Vision/GUI Node: Powered by heavy multimodal models (e.g., gpt-4o). It perceives desktop environments via state-capture, calculates physical X/Y pixel coordinates, and manipulates the browser.

Key Capabilities

1. Physical Browser Automation & Social Delegation

Nexus does not just scrape APIs; it drives a physical Chromium browser. 
Bot Evasion & State Persistence: Utilizes persistent local Chrome profiles to maintain session cookies, bypassing standard headless-browser bot detectors.

Social Media Management:Can autonomously navigate to platforms like X (Twitter), LinkedIn, or GitHub, compose context-aware posts, and publish them on the user's behalf.

2. Deep Web Research & Document Extraction
Capable of breaking down complex research queries into multi-step execution plans. 
Autonomously navigates search engines to bypass SEO spam and find primary sources.
Identifies, downloads, and processes critical documentation (e.g., academic PDFs, technical whitepapers, and financial reports) directly to the local machine.

3. Secure Cloud Execution (E2B Sandbox)
For complex data analysis or mathematical reasoning, Nexus drops into a secure environment.
Integrates an E2B Cloud Sandbox, allowing the agent to autonomously write, execute, and debug Python scripts in a headless Linux environment.
Instantly verifies its own logic and mathematical outputs before returning the final result to the user.
Tech Stack
Agentic Framework: LangGraph
Browser Automation: browser-use / Playwright 
Execution Sandbox: E2B Code Interpreter
LLM Integrations: OpenAI API (GPT-4o / GPT-4o-mini)
Setup & Execution 
1. Clone the repository and install dependencies:
```bash
git clone [https://github.com/YourUsername/Project-Nexus.git](https://github.com/YourUsername/Project-Nexus.git)
cd Project-Nexus
pip install -r requirements.txt


2. Environment Configuration:
Create a .env file in the root directory. Add the required API keys and configure the telemetry bypass to prevent dependency collisions:
OPENAI_API_KEY="your_api_key_here"
E2B_API_KEY="your_e2b_key_here"
ANONYMIZED_TELEMETRY=false

3. Initialize the Agent:
python agent_graph.py

