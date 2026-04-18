import sys
sys.path.insert(0, '.')
from src.job_parser import parse_job_manual
from src.utils import save_json, get_project_root

job_data = parse_job_manual(
    company="Ping Data Intelligence",
    title="Senior Software Engineer",
    url="https://news.ycombinator.com/item?id=47601859",
    description="""Senior Software Engineer | Ping Data Intelligence | ONSITE (Delhi, India) | Full-Time | https://www.pingintel.com\n\nPing Data Intelligence is a dynamic startup based in Miami, FL, revolutionizing the property insurance sector with cutting-edge web technologies and ML-powered tools. Despite rapid growth, we retain the stability of a self-funded, profitable company. Role Overview: As a Senior Software Engineer at Ping, you will work onsite in Delhi, India, sitting alongside our data entry team to increase efficiency, streamline processes through ML and UI improvements, and triage and fix bugs that occur overnight (US time). You will have a direct, daily impact on production quality and team productivity. Occasional work from home is available. Responsibilities:\n\nWork closely with the data entry team to identify bottlenecks, streamline workflows, and build tooling that increases throughput and accuracy. Develop and implement ML-driven and UI-based improvements to internal processes. Triage and resolve production bugs that arise overnight, ensuring smooth operations for US-based customers each morning. Collaborate with the US-based engineering team to integrate APIs, optimize data flow, and ship frontend and backend improvements. Oversee projects from problem identification through deployment, including architecting solutions, running experiments, and managing rollouts.""",
    tags=["react", "typescript", "python", "django", "scss", "redux-toolkit", "jest", "webpack", "node.js", "git", "aws", "machine-learning", "docker"],
    location="Delhi, India",
    requirements=["Minimum 5 years of experience in software development", "Strong proficiency in React, TypeScript, and modern frontend practices", "Comfort working across the stack — willingness to dig into backend (Python/Django) and ML pipelines as needed", "Proven track record of deploying and maintaining production web applications", "Strong debugging and problem-solving skills, especially under time pressure"],
    preferred_qualifications=["Experience with machine learning workflows or data processing pipelines", "Familiarity with Python/Django backend development", "Knowledge of cloud services (AWS) and containerization (Docker)", "Experience in insurance, fintech, or data-intensive industries"],
    notes="Extracted Job ID: ycombinator_47601859"
)

jobs_dir = get_project_root() / "data" / "jobs"
jobs_dir.mkdir(parents=True, exist_ok=True)
save_json(job_data, jobs_dir / f"job-{job_data['id'][:8]}.json")
print(job_data['id'])
