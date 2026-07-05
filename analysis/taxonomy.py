"""Skill/tool/framework taxonomy for categorization."""

# Longest phrases first when matching (handled in extractor)
CLOUD_PLATFORMS = [
    "Google Cloud Platform", "Google Cloud", "Microsoft Azure", "Amazon Web Services",
    "AWS", "Azure", "GCP", "Oracle Cloud", "IBM Cloud", "DigitalOcean",
]

FRAMEWORKS = [
    "Spring Boot", "LangGraph", "LangChain", "LlamaIndex", "FastAPI", "TensorFlow",
    "PyTorch", "Scikit-learn", "React Native", "Next.js", "Node.js", "Express.js",
    "Angular", "Vue.js", "Vue", "React", "Django", "Flask", "Spring", "Hibernate",
    ".NET", "Dotnet", "Ruby on Rails", "Laravel", "Bootstrap", "Tailwind",
    "Apache Spark", "Apache Kafka", "Hadoop", "LangSmith", "CrewAI", "AutoGen",
    "Selenium", "TestNG", "JUnit", "Pytest", "Behave",
]

TECHNOLOGIES = [
    "Retrieval Augmented Generation", "Prompt Engineering", "Vector Databases",
    "Vector Database", "Agentic AI", "Generative AI", "Gen AI", "GenAI",
    "Machine Learning", "Deep Learning", "Natural Language Processing",
    "Large Language Model", "Large Language Models", "Artificial Intelligence",
    "Data Science", "Data Analytics", "Business Intelligence", "DevOps",
    "MLOps", "LLMOps", "CI/CD", "Microservices", "REST API", "REST APIs",
    "RAG", "LLM", "LLMs", "NLP", "ETL", "Big Data", "IoT", "Blockchain",
    "Computer Vision", "MCP", "Fine-tuning", "Embeddings",
]

TOOLS = [
    "VS Code", "Visual Studio Code", "Visual Studio", "Power BI", "Tableau",
    "Looker Studio", "Looker", "Jupyter", "Jupyter Notebook", "Docker", "Git",
    "GitHub", "GitLab", "Bitbucket", "Jenkins", "Terraform", "Ansible",
    "Kubernetes", "Helm", "Postman", "Swagger", "Jira", "Confluence",
    "Snowflake", "Databricks", "Redshift", "BigQuery", "Athena", "SageMaker",
    "FAISS", "Pinecone", "Weaviate", "pgvector", "MongoDB", "PostgreSQL",
    "MySQL", "Redis", "Elasticsearch", "Kafka", "Airflow", "dbt",
    "Excel", "MS Excel", "PowerPoint", "SharePoint", "Slack", "Figma",
    "OpenAI", "ChatGPT", "Claude", "Gemini", "Hugging Face", "Ollama",
    "Arize", "LangSmith", "MLflow", "Kubeflow", "Grafana", "Prometheus",
    "Linux", "Unix", "Windows", "Android", "iOS",
]

PROGRAMMING_SKILLS = [
    "TypeScript", "JavaScript", "Python", "Java", "C++", "C#", "Go", "Golang",
    "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "MATLAB",
    "SQL", "PL/SQL", "T-SQL", "HTML", "CSS", "Shell", "Bash", "PowerShell",
    "Objective-C", "Perl", "Dart", "Lua", "VBA", "ABAP",
]

DOMAIN_SKILLS = [
    "Data Analysis", "Data Engineering", "Data Modeling", "Data Warehousing",
    "Software Development", "Full Stack Development", "Backend Development",
    "Frontend Development", "API Integration", "System Design", "Agile", "Scrum",
    "Project Management", "Stakeholder Management", "Problem Solving",
    "Communication", "Leadership", "Testing", "QA", "Automation Testing",
    "Cloud Computing", "Network Security", "Cybersecurity", "Statistics",
    "A/B Testing", "Product Management", "UI/UX", "Technical Writing",
]

# Aliases map variant → canonical display name
ALIASES = {
    "generative ai": "Generative AI",
    "gen ai": "Generative AI",
    "genai": "Generative AI",
    "langchain": "LangChain",
    "langgraph": "LangGraph",
    "llamaindex": "LlamaIndex",
    "fastapi": "FastAPI",
    "nodejs": "Node.js",
    "nextjs": "Next.js",
    "reactjs": "React",
    "vuejs": "Vue.js",
    "postgresql": "PostgreSQL",
    "mongo": "MongoDB",
    "k8s": "Kubernetes",
    "ml": "Machine Learning",
    "ai": "Artificial Intelligence",
    "nlp": "NLP",
    "rag": "RAG",
    "llm": "LLM",
    "llms": "LLM",
    "mcp": "MCP",
    "aws": "AWS",
    "gcp": "GCP",
    "py": "Python",
    "js": "JavaScript",
    "ts": "TypeScript",
    "dotnet": ".NET",
    "powerbi": "Power BI",
    "vscode": "VS Code",
    "ci/cd": "CI/CD",
    "rest api": "REST API",
    "rest apis": "REST API",
    "agentic ai": "Agentic AI",
    "prompt engineering": "Prompt Engineering",
    "vector databases": "Vector Databases",
    "vector database": "Vector Databases",
    "retrieval augmented generation": "RAG",
}

CATEGORY_MAP: dict[str, str] = {}
for item in CLOUD_PLATFORMS:
    CATEGORY_MAP[item.lower()] = "cloud"
for item in FRAMEWORKS:
    CATEGORY_MAP[item.lower()] = "framework"
for item in TECHNOLOGIES:
    CATEGORY_MAP[item.lower()] = "technology"
for item in TOOLS:
    CATEGORY_MAP[item.lower()] = "tool"
for item in PROGRAMMING_SKILLS + DOMAIN_SKILLS:
    CATEGORY_MAP[item.lower()] = "skill"

ALL_KNOWN = sorted(
    set(CLOUD_PLATFORMS + FRAMEWORKS + TECHNOLOGIES + TOOLS + PROGRAMMING_SKILLS + DOMAIN_SKILLS),
    key=len,
    reverse=True,
)
