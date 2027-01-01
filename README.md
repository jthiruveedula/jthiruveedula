<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/section-narrow-dark.svg#still">
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/section-narrow-light.svg#still">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/section-dark.svg#still">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/section-light.svg#still">
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/section-narrow-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/section-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/section-dark.svg">
  <img src="assets/section-light.svg" width="100%" alt="Jagadeesh Thiruveedula, Forward Deployed AI Architect. A cutaway building against a city skyline: a library for grounded retrieval, a vault room for private LLM apps and a gated workshop for safe agents. Below ground, 1B+ records a day, a settling tank, a cost control valve and a 500 TB HIPAA archive feed data up into the rooms: eleven years of data engineering underneath.">
</picture>

<br>

**Jagadeesh Thiruveedula** · Forward Deployed AI Architect · production RAG over **50M+** documents

I embed with enterprise teams to take GenAI from demo to production — private LLM applications, retrieval systems with grounded citations, and agents that use tools safely under governance. Eleven years of data engineering underneath: the pipelines, migrations, and cost controls that make AI systems hold up once real traffic arrives.

**[Portfolio](https://jthiruveedula.github.io)** · **[LinkedIn](https://linkedin.com/in/jagadeesh-thiruveedula)** · **[Email](mailto:jagadeeshthiruveedula77@gmail.com)**

Open to GenAI architecture reviews, consulting, and open-source collaboration.

## GenAI, end to end

A demo answer is the easy part. These are the pieces around the model that let a team rely on it. Not every question visits every room: agents, app calls and containers join only when the job needs them.

<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/question-narrow-dark.svg#still">
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/question-narrow-light.svg#still">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/question-dark.svg#still">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/question-light.svg#still">
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/question-narrow-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/question-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/question-dark.svg">
  <img src="assets/question-light.svg" width="100%" alt="One question, end to end: a cutaway building with eight numbered rooms joined by a glass tube. A yellow capsule carries the question through Ask, Guard, Find, Answer, Decide, Act, Run and Watch. Not every question needs every room. The basement shows the agent harness keeping costs down with a prompt cache, model routing, rented GPUs and user limits. The lists below explain each one.">
</picture>

1. **Ask** — Someone on a customer care or internal business team asks in plain language.
2. **Guard** — Access controls decide who can use what, and model guardrails check how the model is used.
3. **Find** — PDFs and SharePoint files are converted to text and loaded into a vector database; search returns the top passages.
4. **Answer** — An LLM summarizes those passages into a grounded answer, with citations back to the source.
5. **Decide** — When the request needs more than an answer, an agent built on Google's Agent Development Kit (ADK) picks a tool.
6. **Act** — The tool calls backend apps over HTTP APIs, so users can reach those apps through the agent.
7. **Run** — If the job needs code, a Rust container starts on demand and runs the program.
8. **Watch** — Monitoring watches the system in use.

**In the basement: keeping the bill under control.** The agent harness is the layer that runs the agents, and it is where cost gets managed.

- **Cache** — Prompt caching reuses context that repeats between calls, instead of paying full price for it each time.
- **Route** — Multi-model routing matches each task to a fitting model, so large models are saved for work that needs them.
- **Host** — Routine tasks go to a model hosted on rented GPUs.
- **Limit** — Per-user quotas inside the organization stop one person's usage from spiking the cost.

## Selected work

<p>
<a href="https://github.com/jthiruveedula/learning-bytes"><picture><source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-learning-bytes-dark.svg#still"><source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/poster-learning-bytes-light.svg#still"><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-learning-bytes-wide-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-learning-bytes-wide-light.svg#still"><source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/poster-learning-bytes-dark.svg"><source media="(max-width: 767px)" srcset="assets/poster-learning-bytes-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-learning-bytes-wide-dark.svg"><img src="assets/poster-learning-bytes-wide-light.svg" width="840" alt="learning-bytes: an open-air learning lab where a visitor works a lever on a giant cutaway machine, with data storage at one end and a small AI helper at the other."></picture></a>
<a href="https://github.com/jthiruveedula/agentkit"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-agentkit-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-agentkit-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-agentkit-dark.svg"><img src="assets/poster-agentkit-light.svg" width="418" alt="agentkit: a giant toolbox of tools feeding four work benches."></picture></a>
<a href="https://github.com/jthiruveedula/databricks-cross-cloud-migration"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-databricks-cross-cloud-migration-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-databricks-cross-cloud-migration-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-databricks-cross-cloud-migration-dark.svg"><img src="assets/poster-databricks-cross-cloud-migration-light.svg" width="418" alt="databricks-cross-cloud-migration: a cable car carrying crates between three cloud islands."></picture></a>
<a href="https://github.com/jthiruveedula/GenAI-quest"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-genai-quest-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-genai-quest-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-genai-quest-dark.svg"><img src="assets/poster-genai-quest-light.svg" width="418" alt="GenAI-quest: a small hero facing a horned boss in a castle gate."></picture></a>
<a href="https://github.com/jthiruveedula/agent-memory-mcp"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-agent-memory-mcp-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-agent-memory-mcp-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-agent-memory-mcp-dark.svg"><img src="assets/poster-agent-memory-mcp-light.svg" width="418" alt="agent-memory-mcp: an archive cabinet whose drawers are joined by threads."></picture></a>
<a href="https://github.com/jthiruveedula/genai-data-platform"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-genai-data-platform-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-genai-data-platform-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-genai-data-platform-dark.svg"><img src="assets/poster-genai-data-platform-light.svg" width="418" alt="genai-data-platform: a school building standing over large data pipes."></picture></a>
<a href="https://github.com/jthiruveedula/kids-memory-games"><picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/poster-kids-memory-games-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="assets/poster-kids-memory-games-light.svg#still"><source media="(prefers-color-scheme: dark)" srcset="assets/poster-kids-memory-games-dark.svg"><img src="assets/poster-kids-memory-games-light.svg" width="418" alt="kids-memory-games: a playground of giant memory cards, two turned to matching stars."></picture></a>
</p>

- **[learning-bytes](https://github.com/jthiruveedula/learning-bytes)** · [Start the course](https://jthiruveedula.github.io/learning-bytes/)<br>Free interactive course on how data and AI platforms work inside, from storage to GenAI. Break each simulator, then fix it. *HTML*
- **[agentkit](https://github.com/jthiruveedula/agentkit)** · [Site](https://jthiruveedula.github.io/agentkit/)<br>One setup for agents, skills and hooks across Claude Code, Copilot, Cursor and Antigravity. *Python · TypeScript*
- **[databricks-cross-cloud-migration](https://github.com/jthiruveedula/databricks-cross-cloud-migration)** · [Site](https://jthiruveedula.github.io/databricks-cross-cloud-migration/)<br>Runbooks for moving Databricks between Azure, AWS and GCP. *Astro · Python*
- **[GenAI-quest](https://github.com/jthiruveedula/GenAI-quest)** · [Play](https://jthiruveedula.github.io/GenAI-quest/)<br>A browser game that teaches generative AI through interactive labs and boss puzzles. *React · TypeScript*
- **[agent-memory-mcp](https://github.com/jthiruveedula/agent-memory-mcp)** · [Docs](https://jthiruveedula.github.io/agent-memory-mcp/)<br>MCP server that gives agents persistent memory and a knowledge graph, stored in SQLite. *TypeScript · MCP*
- **[genai-data-platform](https://github.com/jthiruveedula/genai-data-platform)** · [Site](https://jthiruveedula.github.io/genai-data-platform/)<br>Course on building GenAI data platforms on AWS, Azure, GCP or open source. *Astro*
- **[kids-memory-games](https://github.com/jthiruveedula/kids-memory-games)** · [Play](https://jthiruveedula.github.io/kids-memory-games/)<br>Calm memory, puzzle and car games for young children, ages 2 and up. No ads, no accounts, no tracking. *JavaScript*

<details>
<summary><b>More projects</b></summary>
<br>

**Migration and data**: [snowflake-to-bigquery-migration-toolkit](https://github.com/jthiruveedula/snowflake-to-bigquery-migration-toolkit) · [LLM-SQL-Agent](https://github.com/jthiruveedula/LLM-SQL-Agent) · [data-lakehouse-modern-stack](https://github.com/jthiruveedula/data-lakehouse-modern-stack)

**Retrieval**: [rag-pipeline-gcp-vertexai](https://github.com/jthiruveedula/rag-pipeline-gcp-vertexai) · [vector-db-benchmarking-suite](https://github.com/jthiruveedula/vector-db-benchmarking-suite)

**Home**: [calm-home](https://github.com/jthiruveedula/calm-home)

</details>

## How I work

<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/method-narrow-dark.svg#still">
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/method-narrow-light.svg#still">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/method-dark.svg#still">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/method-light.svg#still">
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/method-narrow-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/method-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/method-dark.svg">
  <img src="assets/method-light.svg" width="100%" alt="How I work, as one small building in four stages along a hillside. Embed: on-site with your team. Prototype: working demo in days. Evaluate: grounded accuracy, eval harness. Harden: governed, cost-controlled.">
</picture>

## The journey

<a href="https://jthiruveedula.github.io/journey/">
<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/street-narrow-dark.svg#still">
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/street-narrow-light.svg#still">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/street-dark.svg#still">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/street-light.svg#still">
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/street-narrow-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/street-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/street-dark.svg">
  <img src="assets/street-light.svg" width="100%" alt="Career journey, 2015 to now, drawn as one city street from warehouses to a spire. Opens the 3D city.">
</picture>
</a>

[Walk the whole city in 3D](https://jthiruveedula.github.io/journey/)

- **Mid-2026 to now** · **UnitedHealth Group** · Forward Deployed AI Architect
- **2025–26** · **John Wiley & Sons** · Forward Deployed AI Architect<br>RAG over 50M+ documents, with grounded, cited answers. Knowledge assistants help customer care teams answer queries faster and route them to AI; research agents help internal business teams make better-informed decisions.
- **2024–25** · **Definity** · Forward Deployed Data Architect<br>Four-month mainframe migration to BigQuery and GCP: GenAI translation of COBOL to BigQuery + PySpark across 12 workstreams, with a semantic-fidelity eval harness.
- **2024** · **NRG Energy** · Forward Deployed Data Architect<br>Directed AWS → GCP Databricks migration.
- **2022–24** · **HCA Healthcare** · Lead Data Engineer<br>GenAI accelerators that shortened delivery timelines; 500 TB HIPAA migration to GCP.
- **2019–22** · **Charles Schwab** · Senior Data Engineer<br>Multi-PB Hadoop/Teradata → GCP migration; 1B+ daily records.
- **2015–19** · **DSO MCS Group, InnoMinds** · Data & ETL Engineer<br>Enterprise warehousing and reusable Talend frameworks.

## Now

- **Agent infrastructure** — MCP servers, multi-agent orchestration on Google ADK, A2A agents with eval harnesses and human-in-the-loop controls.
- **Portable agent tooling** — vendor-neutral foundations that work across Claude Code, Copilot, and Cursor.
- **Side project** — AI-generated options and equity signals.

## Toolkit

<details>
<summary><b>Models, retrieval, evaluation, data and delivery</b></summary>
<br>

**LLMs & agents** — Claude, Gemini, GPT, Llama · LangGraph, Google ADK, MCP, A2A, DSPy<br>
**Retrieval** — Vertex AI Vector Search, pgvector, Pinecone, Weaviate · hybrid search, reranking<br>
**Evaluation** — RAGAS, LangSmith, Langfuse, Arize Phoenix, LLM-as-judge<br>
**Data & cloud** — GCP (BigQuery, Dataflow, Pub/Sub), AWS, Databricks, Snowflake · Spark, Kafka, Airflow, dbt<br>
**Delivery** — Python, SQL, Terraform, Docker, Kubernetes, GitHub Actions · VPC-SC, CMEK, HIPAA / SOC 2

</details>

## The last year

<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/terrain-narrow-dark.svg#still">
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/terrain-narrow-light.svg#still">
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/terrain-dark.svg#still">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terrain-light.svg#still">
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/terrain-narrow-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/terrain-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/terrain-dark.svg">
  <img src="assets/terrain-light.svg" width="100%" alt="My last year on GitHub as a mountain range: 3,392 contributions, 2,475 on weekdays and 917 at the weekend. So far the week of 27 Dec has 840; the busiest week, from 27 Dec 2026, had 840.">
</picture>

<br>

<sub>B.Tech, JNTU Hyderabad · Advanced Certificate in Blockchain & DLT, IIIT Hyderabad · Featured in the Free Press Journal (2025)</sub>
