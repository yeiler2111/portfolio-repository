# -*- coding: utf-8 -*-
"""Versión en inglés de `cv_data.py`. Mismos hechos y cifras: al cambiar uno, cambiar el otro."""

from cv_data import CONTACT, NAME, PORTFOLIO_TXT, PORTFOLIO_URL  # noqa: F401

ROLE = "FULL STACK ENGINEER"
SUBROLE = "Systems Engineering graduate"

PROFILE = (
    "Full Stack Engineer (Universidad del Magdalena, 2026) with over 3 years of experience building "
    "solutions for high-impact public and private organisations (ICFES, Minsalud, UGPP, financial "
    "sector). Strong in frontend — Vue.js, React, Angular, microfrontends — with real command of "
    "backend: NestJS, Python, C# .NET, RESTful APIs, relational and non-relational databases. Full "
    "view of the software lifecycle: architecture, design patterns, clean code, AWS deployment and "
    "CI/CD pipelines. I run a product of my own in production, which adds support and operations to "
    "development. Highly productive with AI tools and language models, integrating MCP servers and "
    "custom skills into the workflow."
)

PROFILE_SHORT = (
    "Full Stack Engineer with over 3 years of experience in high-impact projects for the public and "
    "private sectors (ICFES, Minsalud, UGPP, financial sector). Strong in frontend —Vue.js, React, "
    "Angular, microfrontends— with real command of backend (NestJS, Python, C# .NET) and AWS cloud "
    "infrastructure. Own product in production, from development to operations. Highly productive "
    "with AI and LLMs: MCP servers and skills built into the workflow."
)

EXPERIENCE = [
    {
        "role": "Full Stack Developer",
        "company": "Alegra",
        "period": "Dec 2025 – Present",
        "bullets": [
            "Development and maintenance of Vue.js microfrontends with a high-performance modular architecture; owner of 2 microfrontends, plus cross-team work on others.",
            "Management of dependency architecture, library compatibility and integration strategies across modules.",
            "Integration of MCP servers (Model Context Protocol) and custom skills into the development workflow; own MCP server connecting it to Google Chat.",
            "Advanced use of language models (LLMs): integration, strategic prompting and automation of development tasks.",
            "AWS infrastructure management: cloud service configuration, environments and deployments.",
            "Implementation and optimisation of CI/CD pipelines for continuous delivery and automated deployments.",
            "Unit (Jest, Vitest) and end-to-end testing (Playwright, Cypress) covering critical production scenarios.",
            "Advanced Git workflow: branching strategies, PRs, code reviews and semantic versioning.",
        ],
    },
    {
        "role": "Full Stack Developer",
        "company": "Fryends",
        "period": "May 2025 – Sep 2025",
        "bullets": [
            "UGPP project: NestJS backend with a layered architecture (controller, service, repository).",
            "Redis caching that cut system response times by 30%.",
            "React frontend with Remix: modules using WebSockets for real-time communication.",
            "Unit test suite with Jest and an email notification system.",
        ],
    },
    {
        "role": "Frontend Developer",
        "company": "IkiTech Solutions",
        "period": "Jan 2025 – Feb 2025",
        "bullets": [
            "React (Next.js) frontend for Monokera (financial sector), through IkiTech's specialised staffing line.",
            "Asynchronous state management with TanStack Query; unit tests with Jest.",
            "Collaborative Git workflows and branching strategy.",
        ],
    },
    {
        "role": "Full Stack Developer",
        "company": "M&T Consulting",
        "period": "Jul 2024 – Feb 2025",
        "bullets": [
            "ICFES project: NestJS backend for mass PDF generation of academic results.",
            "Minsalud project: Vue 3 + Pinia frontend over the national healthcare provider registry (61,000+ providers and 76,000+ sites), with role management and public modules.",
            "Frontend technical leadership within a team of 3 developers; delivered on schedule.",
        ],
    },
    {
        "role": "Backend Developer",
        "company": "UnoYCero Digital",
        "period": "Jan 2024 – Jan 2025",
        "bullets": [
            "Python authentication system with OAuth2 and JWT, adopted as the standard for future projects.",
            "Angular proof of concept; collaboration on C# and Java Spring Boot projects.",
        ],
    },
    {
        "role": "Frontend Developer & Support",
        "company": "Global e-Health",
        "period": "Aug 2023 – Sep 2024",
        "bullets": [
            "Appointment and tele-support modules: Vue 2 frontend + C# .NET backend.",
            "Serverless AWS infrastructure: Lambda, API Gateway, Route 53, Nginx; replicable snapshots.",
            "Jitsi (video calls) and DCM4CHE (DICOM imaging for telemedicine) setup.",
            "Achievement: replicable infrastructure cut deployment times by 40%.",
        ],
    },
]

SKILLS = [
    (
        "Frontend",
        "Vue.js 2/3 (Pinia, VueBootstrap, NuxtUI) · Nuxt.js · Microfrontends · React (Next.js, Remix) · "
        "React Native · Angular (Material) · TypeScript / JavaScript · HTML5 · CSS3 · Tailwind CSS · "
        "Testing Library · Electron · Capacitor (APKs)",
    ),
    (
        "Backend",
        "NestJS · Node.js (Express) · Python (Flask, FastAPI, batch scripts) · OCR / image to text · "
        "Speech-to-text · Open source ML/AI libraries · C# .NET · Java Spring Boot · RESTful APIs · "
        "Microservices · PDF generation",
    ),
    (
        "Cloud & DevOps",
        "AWS (S3, Lambda, Lightsail, CloudFront, API Gateway, Route 53) · CI/CD pipelines · Docker · "
        "Nginx · Ubuntu Server · Certbot / SSL · Serverless architecture",
    ),
    (
        "Databases",
        "PostgreSQL · MySQL · SQL Server · MongoDB · Redis · Query optimisation · Data modelling",
    ),
    (
        "Testing & QA",
        "Jest · Vitest (Unit Testing) · Playwright · Cypress (E2E Testing) · Postman · Swagger",
    ),
    (
        "AI & LLMs",
        "Advanced use of language models · MCP servers and custom skills in the development workflow · "
        "Own MCP server (Google Chat) · Strategic prompting",
    ),
    (
        "Tools",
        "Git (branching, PRs, code review) · WebSockets · JWT · OAuth2 / OpenID · WhatsApp Business API · "
        "Mirth Connect · Jitsi · DCM4CHE",
    ),
]

EDUCATION = {
    "degree": "SYSTEMS ENGINEERING",
    "school": "Universidad del Magdalena",
    "place": "Santa Marta, Colombia",
    "extra": "Professional engineering license (COPNIA, Colombia)",
    "date": "Graduated: 16 May 2026",
}

LANGUAGES = [("Spanish", "Native"), ("English", "Basic technical reading")]

REFERENCES = "Available on request."

HIGHLIGHTS = [
    ("−40%", "deployment time, Global e-Health"),
    ("−30%", "response time, Fryends"),
    ("61,000+", "providers in the Minsalud registry"),
    ("264", "automated tests, Ecoplayas"),
]

PROJECTS = [
    (
        "Tocata",
        "Own product in production",
        "Song request management for karaoke bars: three applications (Electron, Android and QR web) on "
        "a real-time backend, with a prioritised queue and a song recommender.",
        "Vue 3 · TypeScript · Express · Socket.IO · Prisma · PostgreSQL · Redis · AWS Lightsail",
    ),
    (
        "Ecoplayas",
        "App published on Google Play",
        "Beach waste sampling, offline-first with SQLite and deferred sync; 264 automated tests across "
        "the app and the API.",
        "React Native · Expo · TypeScript · Express · PostgreSQL · Vitest",
    ),
]

LABELS = {
    "lang": "en",
    "doc": "Resume",
    "profile": "Professional profile",
    "experience": "Professional experience",
    "projects": "Selected projects",
    "skills": "Technical skills",
    "education": "Education",
    "languages": "Languages",
    "references": "References",
    "phone": "Phone",
    "location": "Location",
    "portfolio": "Portfolio",
}
