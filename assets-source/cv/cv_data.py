# -*- coding: utf-8 -*-
"""
Fuente única de la hoja de vida de Yeiler.

Los dos PDFs publicados en `public/documents/` se generan de aquí con
`build_cv.py`. Antes no existía fuente: los PDFs estaban sueltos y no se podían
actualizar sin rehacerlos a mano.

Coherencia con el sitio: los títulos de puesto, los nombres de empresa y las
métricas deben coincidir con `src/data/data.ts` y `src/data/caseStudies.ts`.
El CV se descarga desde el propio portafolio, así que una discrepancia entre
los dos la ve cualquiera que abra ambos.

Hay un contrato de exclusividad vigente: ni este archivo ni el sitio pueden
ofrecer disponibilidad para trabajo por encargo.
"""

PORTFOLIO_URL = "https://portfolio-yeiler.netlify.app/"
PORTFOLIO_TXT = "portfolio-yeiler.netlify.app"

NAME = "YEILER ANDRÉS SIMÓN ROMERO"
ROLE = "FULL STACK DEVELOPER"
SUBROLE = "Ingeniero de Sistemas"

CONTACT = {
    "email": "yeiler2209@gmail.com",
    "phone": "+57 300-519-9147",
    "location": "Santa Marta, Colombia",
    "github_txt": "github.com/yeiler2111",
    "github_url": "https://github.com/yeiler2111",
    "linkedin_txt": "linkedin.com/in/yeiler-andres-simons-romero-86b578261",
    "linkedin_url": "https://www.linkedin.com/in/yeiler-andres-simons-romero-86b578261/",
}

PROFILE = (
    "Ingeniero de Sistemas Full Stack (Universidad del Magdalena, 2026) con más de 3 años "
    "de experiencia desarrollando soluciones para entidades públicas y privadas de alto "
    "impacto (ICFES, Minsalud, UGPP, sector financiero). Sólida fortaleza en Frontend — "
    "Vue.js, React, Angular, microfrontends — complementada con dominio real de Backend: "
    "NestJS, Python, C# .NET, APIs RESTful y bases de datos relacionales y no relacionales. "
    "Visión completa del ciclo de vida del software: arquitectura, patrones de diseño, "
    "clean code, despliegue en AWS y pipelines CI/CD. Opero un producto propio en producción, "
    "lo que suma soporte y operación al desarrollo. Alta productividad con herramientas de IA "
    "y modelos de lenguaje, integrando MCP servers y skills personalizados al flujo de trabajo."
)

PROFILE_SHORT = (
    "Ingeniero de Sistemas Full Stack con más de 3 años de experiencia en proyectos de alto "
    "impacto para el sector público y privado (ICFES, Minsalud, UGPP, sector financiero). "
    "Fortaleza en Frontend —Vue.js, React, Angular, microfrontends— con dominio real de "
    "Backend (NestJS, Python, C# .NET) e infraestructura cloud en AWS. Producto propio en "
    "producción, del desarrollo a la operación. Alta productividad con IA y LLMs: MCP servers "
    "y skills integrados al flujo de trabajo."
)

EXPERIENCE = [
    {
        "role": "Desarrollador Full Stack",
        "company": "Alegra",
        "period": "Dic. 2025 – Actualidad",
        "bullets": [
            "Desarrollo y mantenimiento de microfrontends en Vue.js con arquitectura modular de alto rendimiento; responsable de 2 microfrontends y trabajo transversal en los de otros equipos.",
            "Gestión de arquitectura de dependencias, compatibilidad de librerías y estrategias de integración entre módulos.",
            "Integración de MCP servers (Model Context Protocol) y skills personalizados al flujo de desarrollo; MCP server propio para conectarlo con Google Chat.",
            "Uso avanzado de modelos de lenguaje (LLMs): integración, prompting estratégico y automatización de tareas de desarrollo.",
            "Gestión de infraestructura en AWS: configuración de servicios cloud, entornos y despliegues.",
            "Implementación y optimización de pipelines CI/CD para entrega continua y despliegues automatizados.",
            "Testing unitario (Jest, Vitest) y end-to-end (Playwright, Cypress) con cobertura de escenarios críticos en producción.",
            "Flujo avanzado con Git: branching strategies, PRs, code reviews y versionado semántico.",
        ],
    },
    {
        "role": "Desarrollador Full Stack",
        "company": "Fryends",
        "period": "May. 2025 – Sep. 2025",
        "bullets": [
            "Proyecto UGPP: backend en NestJS con arquitectura en capas (controlador, servicio, repositorio).",
            "Implementación de Redis para caché, logrando reducción del 30% en tiempos de respuesta del sistema.",
            "Frontend en React con Remix: módulos con WebSockets para comunicación en tiempo real.",
            "Suite de pruebas unitarias con Jest y sistema de notificaciones por correo electrónico.",
        ],
    },
    {
        "role": "Desarrollador Frontend",
        "company": "IkiTech Solutions",
        "period": "Ene. 2025 – Feb. 2025",
        "bullets": [
            "Frontend en React (Next.js) para Monokera (sector financiero), dentro de la línea de staffing especializado de IkiTech.",
            "Gestión de estado asincrónico con TanStack Query; pruebas unitarias con Jest.",
            "Gestión de flujos colaborativos con Git y estrategia de branching.",
        ],
    },
    {
        "role": "Desarrollador Full Stack",
        "company": "M&T Consulting",
        "period": "Jul. 2024 – Feb. 2025",
        "bullets": [
            "Proyecto ICFES: backend NestJS para generación masiva de PDFs de resultados académicos.",
            "Proyecto Minsalud: frontend Vue 3 + Pinia sobre el registro nacional de prestadores (61.000+ prestadores y 76.000+ sedes), con gestión de roles y módulos públicos.",
            "Liderazgo técnico en frontend dentro de equipo de 3 desarrolladores; entrega dentro de cronograma.",
        ],
    },
    {
        "role": "Desarrollador Backend",
        "company": "UnoYCero Digital",
        "period": "Ene. 2024 – Ene. 2025",
        "bullets": [
            "Sistema de autenticación en Python con OAuth2 y JWT adoptado como estándar en proyectos futuros.",
            "Prueba de concepto en Angular; colaboración en proyectos con C# y Java Spring Boot.",
        ],
    },
    {
        "role": "Desarrollador Frontend & Soporte",
        "company": "Global e-Health",
        "period": "Ago. 2023 – Sep. 2024",
        "bullets": [
            "Módulos de citas y teleapoyo: frontend Vue 2 + backend C# .NET.",
            "Infraestructura serverless en AWS: Lambda, API Gateway, Route 53, Nginx; snapshots replicables.",
            "Configuración de Jitsi (videollamadas) y DCM4CHE (imágenes DICOM para telemedicina).",
            "Logro: infraestructura replicable redujo tiempos de despliegue en un 40%.",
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
        "NestJS · Node.js (Express) · Python (Flask, FastAPI, scripts batch) · OCR / imagen a texto · "
        "Speech-to-text · Librerías ML/AI open source · C# .NET · Java Spring Boot · APIs RESTful · "
        "Microservicios · Generación de PDFs",
    ),
    (
        "Cloud & DevOps",
        "AWS (S3, Lambda, Lightsail, CloudFront, API Gateway, Route 53) · Pipelines CI/CD · Docker · "
        "Nginx · Ubuntu Server · Certbot / SSL · Arquitectura Serverless",
    ),
    (
        "Bases de Datos",
        "PostgreSQL · MySQL · SQL Server · MongoDB · Redis · Optimización de Consultas · Modelado de Datos",
    ),
    (
        "Testing & QA",
        "Jest · Vitest (Unit Testing) · Playwright · Cypress (E2E Testing) · Postman · Swagger",
    ),
    (
        "IA & LLMs",
        "Uso avanzado de modelos de lenguaje · Integración de MCP servers y skills personalizados "
        "al flujo de desarrollo · MCP server propio (Google Chat) · Prompting estratégico",
    ),
    (
        "Herramientas",
        "Git (branching, PRs, code review) · WebSockets · JWT · OAuth2 / OpenID · WhatsApp Business API · "
        "Mirth Connect · Jitsi · DCM4CHE",
    ),
]

EDUCATION = {
    "degree": "INGENIERÍA DE SISTEMAS",
    "school": "Universidad del Magdalena",
    "place": "Santa Marta, Colombia",
    "extra": "Tarjeta Profesional vigente (COPNIA)",
    "date": "Grado: 16 de mayo de 2026",
}

LANGUAGES = [("Español", "Nativo"), ("Inglés", "Lectura técnica básica")]

# Los PDFs son públicos: nunca incluir nombres ni teléfonos de terceros.
REFERENCES = "Disponibles a solicitud."

# Cifras que ya están en EXPERIENCE y PROJECTS; no añadir aquí ninguna nueva.
HIGHLIGHTS = [
    ("−40%", "tiempo de despliegue, Global e-Health"),
    ("−30%", "tiempo de respuesta, Fryends"),
    ("61.000+", "prestadores en el registro de Minsalud"),
    ("264", "pruebas automatizadas, Ecoplayas"),
]

PROJECTS = [
    (
        "Tocata",
        "Producto propio en producción",
        "Gestión de solicitudes de canciones para karaokes: tres aplicaciones (Electron, Android y web "
        "por QR) sobre un backend en tiempo real, con cola priorizada y recomendador de canciones.",
        "Vue 3 · TypeScript · Express · Socket.IO · Prisma · PostgreSQL · Redis · AWS Lightsail",
    ),
    (
        "Ecoplayas",
        "App publicada en Google Play",
        "Muestreo de residuos en playas, offline-first con SQLite y sincronización diferida; 264 pruebas "
        "automatizadas entre la app y la API.",
        "React Native · Expo · TypeScript · Express · PostgreSQL · Vitest",
    ),
]

LABELS = {
    "lang": "es",
    "doc": "Hoja de vida",
    "profile": "Perfil profesional",
    "experience": "Experiencia profesional",
    "projects": "Proyectos destacados",
    "skills": "Habilidades técnicas",
    "education": "Educación",
    "languages": "Idiomas",
    "references": "Referencias",
    "phone": "Teléfono",
    "location": "Ubicación",
    "portfolio": "Portafolio",
}
