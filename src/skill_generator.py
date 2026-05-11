"""Generate categorized, curated skills from achievements and job tags.

This module transforms flat tag lists into semantic skill categories, applying
archetype-aware weighting, job-posting alignment, and deduplication to produce
clean, human-readable skill sections that respect schema constraints (max 15/category).

Algorithm:
1. Extract tags from high-impact achievements (≥7.0 score)
2. Categorize by semantic type (language, framework, database, etc.)
3. Merge job-posting tags strategically
4. Curate by frequency + archetype boost
5. Format for display (Go, TypeScript, PostgreSQL, etc.)
6. Enforce max 15/category and remove empty categories
"""

import json
from typing import Optional


# Semantic categorization for tags
TAG_CATEGORIES = {
    # Languages
    "languages": {
        "go", "golang", "python", "py", "javascript", "js", "typescript", "ts",
        "java", "rust", "c", "cpp", "c++", "csharp", "c#", "ruby", "php",
        "scala", "kotlin", "r", "matlab", "swift", "objective-c"
    },
    # Web Frameworks
    "frameworks": {
        "react", "reactjs", "react.js", "nextjs", "next.js", "vue", "vuejs", "vue.js",
        "angular", "angular.js", "svelte", "remix", "gatsby", "astro",
        "express", "expressjs", "fastapi", "django", "flask", "rails",
        "spring", "spring-boot", "asp.net", "mvc", "laravel", "symfony"
    },
    # Databases & Storage
    "databases": {
        "postgresql", "postgres", "mysql", "mariadb", "sqlite", "nosql",
        "mongodb", "mongo", "dynamodb", "cassandra", "elasticsearch", "redis",
        "firestore", "datastore", "cosmosdb", "neo4j", "memcached",
        "supabase", "cockroachdb", "tidb", "planetscale"
    },
    # Cloud & Infrastructure
    "infrastructure": {
        "aws", "amazon-web-services", "gcp", "google-cloud-platform", "azure",
        "docker", "kubernetes", "k8s", "terraform", "cloudformation",
        "docker-compose", "nginx", "apache", "jenkins", "gitlab-ci",
        "github-actions", "circleci", "travis-ci", "heroku", "vercel",
        "netlify", "cloudflare", "akamai", "cdn", "load-balancing",
        "hashicorp", "ansible", "vagrant", "ec2", "s3", "gke",
        "aks", "ecs", "lambda", "cloud-functions", "cloud-run"
    },
    # AI/ML & Data
    "ai-ml": {
        "llm", "langchain", "lang-chain", "crewai", "crew-ai", "autogen",
        "auto-gen", "openai", "open-ai", "anthropic", "gemini", "claude",
        "rag", "retrieval-augmented-generation", "embeddings", "vector-db",
        "pinecone", "weaviate", "llamaindex", "llama-index",
        "machine-learning", "ml", "deep-learning", "dl", "tensorflow", "tf",
        "pytorch", "scikit-learn", "pandas", "numpy", "spark", "hadoop",
        "natural-language-processing", "nlp", "computer-vision", "cv",
        "generative-ai", "gen-ai", "fine-tuning", "prompt-engineering"
    },
    # DevOps & Observability
    "devops": {
        "ci-cd", "cicd", "devops", "monitoring", "logging", "observability",
        "datadog", "prometheus", "grafana", "splunk", "ecs", "fargate",
        "serverless", "containerization", "orchestration", "apt", "yum",
        "apt-get", "brew", "package-management"
    },
    # Architectural Patterns & Methodologies
    "architecture": {
        "microservices", "distributed-systems", "event-driven",
        "event-driven-architecture", "message-queue", "kafka", "rabbitmq",
        "websocket", "real-time", "state-management", "caching", "cdn",
        "rest-api", "restful", "graphql", "grpc", "soap", "soap-api",
        "api-design", "oop", "object-oriented-programming", "functional",
        "reactive", "async", "threading", "concurrency", "parallelism",
        "scalability", "load-balancing", "replication"
    },
    # Testing & Quality
    "quality": {
        "testing", "unit-testing", "integration-testing", "e2e", "e2e-testing",
        "end-to-end-testing", "tdd", "test-driven-development",
        "automated-testing", "performance-testing", "load-testing",
        "security-testing", "qa", "code-review", "documentation",
        "accessibility", "a11y"
    },
    # Tooling & Utilities
    "tools": {
        "git", "github", "gitlab", "bitbucket", "npm", "yarn", "pnpm",
        "webpack", "vite", "rollup", "babel", "eslint", "prettier",
        "jira", "asana", "trello", "confluence", "slack", "figma",
        "postman", "insomnia", "rest-client", "graphql-playground",
        "vscode", "vim", "emacs", "intellij", "android-studio",
        "xcode"
    }
}

# Human-readable formatting for tags
TAG_FORMATTING = {
    # Languages
    "go": "Go",
    "golang": "Go",
    "python": "Python",
    "py": "Python",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "java": "Java",
    "rust": "Rust",
    "c": "C",
    "cpp": "C++",
    "c++": "C++",
    "csharp": "C#",
    "c#": "C#",
    "ruby": "Ruby",
    "php": "PHP",
    "scala": "Scala",
    "kotlin": "Kotlin",
    "r": "R",
    "matlab": "MATLAB",
    "swift": "Swift",
    "objective-c": "Objective-C",

    # Frameworks
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "vue.js": "Vue.js",
    "angular": "Angular",
    "angular.js": "Angular",
    "svelte": "Svelte",
    "remix": "Remix",
    "gatsby": "Gatsby",
    "astro": "Astro",
    "express": "Express.js",
    "expressjs": "Express.js",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "rails": "Rails",
    "spring": "Spring",
    "spring-boot": "Spring Boot",
    "asp.net": "ASP.NET",
    "mvc": "MVC",
    "laravel": "Laravel",
    "symfony": "Symfony",

    # Databases
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "mariadb": "MariaDB",
    "sqlite": "SQLite",
    "nosql": "NoSQL",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "dynamodb": "DynamoDB",
    "cassandra": "Cassandra",
    "elasticsearch": "Elasticsearch",
    "redis": "Redis",
    "firestore": "Firestore",
    "datastore": "Datastore",
    "cosmosdb": "CosmosDB",
    "neo4j": "Neo4j",
    "memcached": "Memcached",
    "supabase": "Supabase",
    "cockroachdb": "CockroachDB",
    "tidb": "TiDB",
    "planetscale": "PlanetScale",

    # Cloud & Infrastructure
    "aws": "AWS",
    "amazon-web-services": "AWS",
    "gcp": "GCP",
    "google-cloud-platform": "Google Cloud",
    "azure": "Azure",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "terraform": "Terraform",
    "cloudformation": "CloudFormation",
    "docker-compose": "Docker Compose",
    "nginx": "Nginx",
    "apache": "Apache",
    "jenkins": "Jenkins",
    "gitlab-ci": "GitLab CI",
    "github-actions": "GitHub Actions",
    "circleci": "CircleCI",
    "travis-ci": "Travis CI",
    "heroku": "Heroku",
    "vercel": "Vercel",
    "netlify": "Netlify",
    "cloudflare": "Cloudflare",
    "akamai": "Akamai",
    "cdn": "CDN",
    "load-balancing": "Load Balancing",
    "hashicorp": "HashiCorp",
    "ansible": "Ansible",
    "vagrant": "Vagrant",
    "ec2": "EC2",
    "s3": "S3",
    "gke": "GKE",
    "aks": "AKS",
    "ecs": "ECS",
    "lambda": "Lambda",
    "cloud-functions": "Cloud Functions",
    "cloud-run": "Cloud Run",

    # AI/ML & Data
    "llm": "LLM",
    "langchain": "LangChain",
    "lang-chain": "LangChain",
    "crewai": "CrewAI",
    "crew-ai": "CrewAI",
    "autogen": "AutoGen",
    "auto-gen": "AutoGen",
    "openai": "OpenAI",
    "open-ai": "OpenAI",
    "anthropic": "Anthropic",
    "gemini": "Gemini",
    "claude": "Claude",
    "rag": "RAG",
    "retrieval-augmented-generation": "RAG",
    "embeddings": "Embeddings",
    "vector-db": "Vector DB",
    "pinecone": "Pinecone",
    "weaviate": "Weaviate",
    "llamaindex": "LlamaIndex",
    "llama-index": "LlamaIndex",
    "machine-learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep-learning": "Deep Learning",
    "dl": "Deep Learning",
    "tensorflow": "TensorFlow",
    "tf": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "scikit-learn",
    "pandas": "pandas",
    "numpy": "NumPy",
    "spark": "Apache Spark",
    "hadoop": "Hadoop",
    "natural-language-processing": "NLP",
    "nlp": "NLP",
    "computer-vision": "Computer Vision",
    "cv": "Computer Vision",
    "generative-ai": "Generative AI",
    "gen-ai": "Generative AI",
    "fine-tuning": "Fine-tuning",
    "prompt-engineering": "Prompt Engineering",

    # Architectures
    "microservices": "Microservices",
    "distributed-systems": "Distributed Systems",
    "event-driven": "Event-Driven Architecture",
    "event-driven-architecture": "Event-Driven Architecture",
    "message-queue": "Message Queues",
    "kafka": "Kafka",
    "rabbitmq": "RabbitMQ",
    "websocket": "WebSocket",
    "real-time": "Real-Time Systems",
    "state-management": "State Management",
    "caching": "Caching",
    "rest-api": "REST API",
    "restful": "REST API",
    "graphql": "GraphQL",
    "grpc": "gRPC",
    "soap": "SOAP",
    "soap-api": "SOAP",
    "api-design": "API Design",
    "oop": "OOP",
    "object-oriented-programming": "OOP",
    "functional": "Functional Programming",
    "reactive": "Reactive Programming",
    "async": "Async/Await",
    "threading": "Threading",
    "concurrency": "Concurrency",
    "parallelism": "Parallelism",
    "scalability": "Scalability",
    "replication": "Replication",

    # Testing
    "testing": "Testing",
    "unit-testing": "Unit Testing",
    "integration-testing": "Integration Testing",
    "e2e": "E2E Testing",
    "e2e-testing": "E2E Testing",
    "end-to-end-testing": "E2E Testing",
    "tdd": "TDD",
    "test-driven-development": "Test-Driven Development",
    "automated-testing": "Automated Testing",
    "performance-testing": "Performance Testing",
    "load-testing": "Load Testing",
    "security-testing": "Security Testing",
    "qa": "QA",

    # Tools
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "bitbucket": "Bitbucket",
    "npm": "npm",
    "yarn": "Yarn",
    "pnpm": "pnpm",
    "webpack": "Webpack",
    "vite": "Vite",
    "rollup": "Rollup",
    "babel": "Babel",
    "eslint": "ESLint",
    "prettier": "Prettier",
    "jira": "Jira",
    "asana": "Asana",
    "trello": "Trello",
    "confluence": "Confluence",
    "slack": "Slack",
    "figma": "Figma",
    "postman": "Postman",
    "insomnia": "Insomnia",
    "vscode": "VS Code",
    "vim": "Vim",
    "emacs": "Emacs",
    "intellij": "IntelliJ",
    "xcode": "Xcode",
}

# Archetype-specific boosts for category relevance
# Higher values prioritize that category's tags during curation
ARCHETYPE_BOOST = {
    "backend-systems": {
        "languages": 1.3,
        "frameworks": 1.0,
        "databases": 1.5,
        "infrastructure": 1.4,
        "ai-ml": 0.8,
        "devops": 1.3,
        "architecture": 1.5,
        "quality": 1.0,
        "tools": 0.9,
    },
    "frontend-web": {
        "languages": 1.2,
        "frameworks": 1.5,
        "databases": 0.6,
        "infrastructure": 0.8,
        "ai-ml": 0.7,
        "devops": 0.9,
        "architecture": 1.0,
        "quality": 1.2,
        "tools": 1.3,
    },
    "ai-engineering": {
        "languages": 1.2,
        "frameworks": 1.0,
        "databases": 1.1,
        "infrastructure": 1.1,
        "ai-ml": 1.8,
        "devops": 0.9,
        "architecture": 1.2,
        "quality": 1.0,
        "tools": 1.0,
    },
    "full-stack": {
        "languages": 1.2,
        "frameworks": 1.2,
        "databases": 1.1,
        "infrastructure": 1.0,
        "ai-ml": 0.9,
        "devops": 1.0,
        "architecture": 1.1,
        "quality": 1.1,
        "tools": 1.2,
    },
}

# Noise tags to deprioritize (too generic, not hiring signals)
NOISE_TAGS = {
    "automation", "api-integration", "optimization", "refactoring",
    "documentation", "best-practices", "code-quality", "maintainability",
    "scalability", "performance", "reliability", "debugging",
    "problem-solving", "communication", "collaboration",
    "leadership", "mentoring", "code-review", "agile",
    "scrum", "kanban", "waterfall", "research", "analysis",
    "planning", "design", "architecture", "implementation",
    "deployment", "maintenance", "operations", "support"
}


def categorize_tag(tag: str) -> Optional[str]:
    """Map a canonical tag to its semantic category, or None if uncategorized."""
    tag_lower = tag.lower().strip()

    for category, tags_set in TAG_CATEGORIES.items():
        if tag_lower in tags_set:
            return category

    return None


def format_tag(tag: str) -> str:
    """Format a tag for human-readable display (e.g., 'go' → 'Go', 'postgresql' → 'PostgreSQL')."""
    tag_lower = tag.lower().strip()
    return TAG_FORMATTING.get(tag_lower, tag)


def _get_archetype_boosts(archetype_name: Optional[str]) -> dict[str, float]:
    """Get category boost multipliers for an archetype."""
    if not archetype_name:
        # Default: all categories equal priority
        return {cat: 1.0 for cat in TAG_CATEGORIES.keys()}

    archetype_lower = archetype_name.lower().strip()
    return ARCHETYPE_BOOST.get(archetype_lower, {cat: 1.0 for cat in TAG_CATEGORIES.keys()})


def generate_skills(
    achievements: list[dict],
    job_tags: list[str] | None = None,
    archetype_name: str | None = None,
    max_per_category: int = 15,
) -> dict[str, list[str]]:
    """Generate categorized skills from achievements and optional job tags.

    Args:
        achievements: List of achievement dicts with 'tags' (list) and 'impact_score' (float).
        job_tags: Optional list of canonical job posting tags to merge.
        archetype_name: Optional archetype name (e.g., 'backend-systems') for prioritization.
        max_per_category: Maximum items per category (default 15, per schema).

    Returns:
        Dict mapping category names to lists of formatted skill strings.
        Example: {'languages': ['Go', 'TypeScript'], 'databases': ['PostgreSQL', 'MongoDB']}

    Algorithm:
    1. Extract tags from achievements with impact_score >= 7.0, count frequency
    2. Categorize all extracted tags
    3. Merge job_tags strategically (prioritize filling weak categories)
    4. Curate by frequency + archetype boost
    5. Format for display
    6. Enforce max_per_category, drop empty categories
    7. Return only 3-4 most relevant categories
    """
    # Step 1: Extract tags from high-impact achievements
    tag_frequency: dict[str, int] = {}
    for ach in achievements:
        if ach.get("impact_score", 0) >= 7.0:
            for tag in ach.get("tags", []):
                tag_lower = tag.lower().strip()
                tag_frequency[tag_lower] = tag_frequency.get(tag_lower, 0) + 1

    if not tag_frequency:
        # Fallback: use all achievements if none qualify
        for ach in achievements:
            for tag in ach.get("tags", []):
                tag_lower = tag.lower().strip()
                tag_frequency[tag_lower] = tag_frequency.get(tag_lower, 0) + 1

    # Step 2: Categorize extracted tags
    categorized: dict[str, list[tuple[str, int]]] = {cat: [] for cat in TAG_CATEGORIES.keys()}
    for tag, freq in tag_frequency.items():
        category = categorize_tag(tag)
        if category:
            categorized[category].append((tag, freq))

    # Step 3: Merge job tags
    job_tags_set = set()
    if job_tags:
        for jt in job_tags:
            jt_lower = jt.lower().strip()
            job_tags_set.add(jt_lower)

            # If this job tag not already in extracted tags, add it to its category
            if jt_lower not in tag_frequency:
                category = categorize_tag(jt_lower)
                if category:
                    # Add with frequency=1 (job requirement)
                    categorized[category].append((jt_lower, 1))

    # Step 4: Curate per category
    archetype_boosts = _get_archetype_boosts(archetype_name)

    curated: dict[str, list[str]] = {}
    for category, tag_list in categorized.items():
        if not tag_list:
            continue

        # Deduplicate: keep max frequency version
        tag_dict: dict[str, int] = {}
        for tag, freq in tag_list:
            if tag not in tag_dict:
                tag_dict[tag] = freq
            else:
                tag_dict[tag] = max(tag_dict[tag], freq)

        # Score each tag: frequency × archetype boost × (1 if job match else 0.8)
        scored_tags = []
        for tag, freq in tag_dict.items():
            # Skip noise
            if tag in NOISE_TAGS:
                continue

            job_match_bonus = 1.2 if tag in job_tags_set else 1.0
            boost = archetype_boosts.get(category, 1.0)
            score = freq * boost * job_match_bonus
            scored_tags.append((tag, score))

        # Sort by score (descending)
        scored_tags.sort(key=lambda x: -x[1])

        # Take top N, format, deduplicate, limit to max_per_category
        formatted_unique = []
        seen_formatted = set()
        for tag, _ in scored_tags:
            formatted = format_tag(tag)
            if formatted not in seen_formatted:
                formatted_unique.append(formatted)
                seen_formatted.add(formatted)
                if len(formatted_unique) >= max_per_category:
                    break

        if formatted_unique:
            curated[category] = formatted_unique

    # Step 5: Keep only top 3-4 categories by total impact
    if len(curated) > 4:
        # Score categories by total impact (sum of tag scores)
        category_scores = {}
        for category in curated:
            # Recalculate to rank categories
            tag_list = categorized[category]
            total_score = sum(freq for _, freq in tag_list)
            category_scores[category] = total_score * archetype_boosts.get(category, 1.0)

        # Keep top categories
        top_categories = sorted(category_scores.items(), key=lambda x: -x[1])[:4]
        curated = {cat: curated[cat] for cat, _ in top_categories}

    # Step 6: Apply sensible category naming (optional prettification)
    return curated


def merge_and_curate_skills(
    experience_skills: dict[str, list[str]],
    archetype_name: str | None = None,
) -> dict[str, list[str]]:
    """Post-process and merge skills from multiple roles.

    This is a secondary function for fine-tuning after skills are generated,
    useful if you want to deduplicate across multiple resume variants or roles.

    Args:
        experience_skills: Dict of category → [skill_list] from generate_skills().
        archetype_name: Optional archetype for re-weighting.

    Returns:
        Merged and deduplicated skills dict.
    """
    merged: dict[str, list[str]] = {}

    for category, skills in experience_skills.items():
        # Deduplicate and preserve order
        seen = set()
        unique = []
        for skill in skills:
            if skill not in seen:
                unique.append(skill)
                seen.add(skill)

        merged[category] = unique

    return merged
