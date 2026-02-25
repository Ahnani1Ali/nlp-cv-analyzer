"""
Générateur de données synthétiques.
Crée des CV réalistes (FR/EN/ES) et des offres d'emploi pour tester le pipeline.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CV_DIR, JOBS_DIR


# ═══════════════════════════════════════════════════════════
#  DONNÉES DE BASE
# ═══════════════════════════════════════════════════════════

FIRST_NAMES_FR = ["Amina", "Lucas", "Fatima", "Thomas", "Chloé", "Mehdi",
                  "Camille", "Youssef", "Léa", "Antoine", "Sofia", "Hugo",
                  "Nadia", "Pierre", "Inès", "Julien", "Yasmina", "Paul"]
LAST_NAMES_FR = ["Martin", "Dupont", "Benali", "Petit", "Moreau", "Nguyen",
                 "Bernard", "El Amrani", "Lefebvre", "Diallo", "Garcia",
                 "Roux", "Koné", "Lambert", "Muller", "Traoré", "Dubois"]

FIRST_NAMES_EN = ["James", "Sarah", "Mohamed", "Emily", "David", "Priya",
                  "Michael", "Aisha", "Daniel", "Chen", "Robert", "Maria",
                  "William", "Fatou", "Anna", "Raj", "Elena", "Omar"]
LAST_NAMES_EN = ["Smith", "Johnson", "Williams", "Patel", "Chen", "Brown",
                 "Wilson", "Singh", "Davis", "Kim", "Miller", "Ahmed",
                 "Taylor", "Okafor", "Anderson", "García", "Thomas", "Lee"]

FIRST_NAMES_ES = ["Carlos", "María", "Alejandro", "Carmen", "Pablo",
                  "Lucía", "Diego", "Ana", "Javier", "Isabel", "Miguel",
                  "Sofía", "Andrés", "Laura", "Fernando", "Valentina"]
LAST_NAMES_ES = ["García", "Rodríguez", "Martínez", "López", "Hernández",
                 "González", "Pérez", "Sánchez", "Ramírez", "Torres",
                 "Flores", "Rivera", "Gómez", "Díaz", "Cruz", "Morales"]

UNIVERSITIES_FR = [
    "Université Paris-Saclay", "École Polytechnique", "INSA Lyon",
    "Université de Bordeaux", "Sorbonne Université", "CentraleSupélec",
    "ENSIMAG Grenoble", "Université de Strasbourg", "IMT Atlantique",
    "Université Claude Bernard Lyon 1", "Télécom Paris",
]
UNIVERSITIES_EN = [
    "MIT", "Stanford University", "University of Toronto",
    "Imperial College London", "ETH Zurich", "UC Berkeley",
    "University of Edinburgh", "TU Munich", "NUS Singapore",
    "University of Melbourne", "Oxford University",
]
UNIVERSITIES_ES = [
    "Universidad Politécnica de Madrid", "Universitat de Barcelona",
    "Universidad de Buenos Aires", "UNAM", "Universidad de Chile",
    "Tecnológico de Monterrey", "Universidad de los Andes",
]

COMPANIES = [
    "Google", "Microsoft", "Amazon", "Meta", "Apple", "Airbus",
    "TotalEnergies", "Capgemini", "Accenture", "Deloitte", "SAP",
    "Thales", "Dassault Systèmes", "OVHcloud", "Société Générale",
    "BNP Paribas", "Orange", "Ubisoft", "Criteo", "Datadog",
    "Startup XYZ", "TechVenture", "InnoSoft", "DataPulse",
    "CloudNine Solutions", "AI Factory", "NeuralWave",
]

SKILLS_POOL = {
    "data_science": ["python", "tensorflow", "pytorch", "scikit-learn",
                     "pandas", "numpy", "sql", "spark", "tableau",
                     "machine learning", "deep learning", "nlp",
                     "computer vision", "statistics", "r"],
    "backend": ["python", "java", "go", "node.js", "django", "flask",
                "spring boot", "postgresql", "mongodb", "redis",
                "docker", "kubernetes", "aws", "rest", "api",
                "microservices", "kafka", "git"],
    "frontend": ["javascript", "typescript", "react", "angular", "vue.js",
                 "html", "css", "sass", "node.js", "git",
                 "webpack", "graphql", "rest"],
    "devops": ["docker", "kubernetes", "jenkins", "terraform", "ansible",
               "aws", "azure", "gcp", "linux", "git", "ci/cd",
               "python", "bash", "monitoring"],
    "management": ["agile", "scrum", "leadership", "project management",
                   "communication", "teamwork", "problem solving",
                   "gestion de projet", "analyse"],
}

EDUCATION_LEVELS = ["bac", "licence", "master", "ingénieur", "phd"]
EDUCATION_WEIGHTS = [0.05, 0.15, 0.45, 0.25, 0.10]


# ═══════════════════════════════════════════════════════════
#  TEMPLATES CV
# ═══════════════════════════════════════════════════════════

CV_TEMPLATE_FR = """
{name}
{email}
{phone}

PROFIL
{profile}

FORMATION
{education}

EXPÉRIENCE PROFESSIONNELLE
{experience}

COMPÉTENCES TECHNIQUES
{skills}

LANGUES
{languages}

CENTRES D'INTÉRÊT
{interests}
"""

CV_TEMPLATE_EN = """
{name}
{email}
{phone}

PROFILE
{profile}

EDUCATION
{education}

WORK EXPERIENCE
{experience}

TECHNICAL SKILLS
{skills}

LANGUAGES
{languages}

INTERESTS
{interests}
"""

CV_TEMPLATE_ES = """
{name}
{email}
{phone}

PERFIL
{profile}

EDUCACIÓN
{education}

EXPERIENCIA PROFESIONAL
{experience}

HABILIDADES TÉCNICAS
{skills}

IDIOMAS
{languages}

INTERESES
{interests}
"""

# ═══════════════════════════════════════════════════════════
#  GÉNÉRATEURS
# ═══════════════════════════════════════════════════════════

def _random_phone(lang):
    if lang == "fr":
        return f"+33 6 {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)}"
    elif lang == "en":
        return f"+1 ({random.randint(200,999)}) {random.randint(100,999)}-{random.randint(1000,9999)}"
    else:
        return f"+34 {random.randint(600,699)} {random.randint(100,999)} {random.randint(100,999)}"


def _generate_profile(lang, domain, exp_years):
    profiles = {
        "fr": {
            "data_science": f"Data Scientist avec {exp_years} ans d'expérience en machine learning et analyse de données. Passionné par l'intelligence artificielle et le traitement du langage naturel. Capable de transformer des données brutes en insights actionnables pour la prise de décision stratégique.",
            "backend": f"Développeur Backend avec {exp_years} ans d'expérience dans la conception d'architectures distribuées et d'APIs RESTful. Expert en développement de microservices et en optimisation de performances. Forte capacité à résoudre des problèmes complexes dans des environnements à haute disponibilité.",
            "frontend": f"Développeur Frontend avec {exp_years} ans d'expérience en développement d'interfaces utilisateur modernes et réactives. Spécialisé dans les frameworks JavaScript et l'optimisation de l'expérience utilisateur.",
            "devops": f"Ingénieur DevOps avec {exp_years} ans d'expérience en automatisation d'infrastructure cloud et en intégration continue. Expert en containerisation et orchestration de services à grande échelle.",
            "management": f"Chef de projet IT avec {exp_years} ans d'expérience en gestion d'équipes techniques et pilotage de projets agiles. Certifié Scrum Master avec une forte capacité de leadership et de communication.",
        },
        "en": {
            "data_science": f"Data Scientist with {exp_years} years of experience in machine learning and data analysis. Passionate about artificial intelligence and natural language processing. Skilled at transforming raw data into actionable insights for strategic decision-making.",
            "backend": f"Backend Developer with {exp_years} years of experience designing distributed architectures and RESTful APIs. Expert in microservices development and performance optimization in high-availability environments.",
            "frontend": f"Frontend Developer with {exp_years} years of experience building modern, responsive user interfaces. Specialized in JavaScript frameworks and user experience optimization.",
            "devops": f"DevOps Engineer with {exp_years} years of experience in cloud infrastructure automation and continuous integration. Expert in containerization and large-scale service orchestration.",
            "management": f"IT Project Manager with {exp_years} years of experience leading technical teams and managing agile projects. Certified Scrum Master with strong leadership and communication skills.",
        },
        "es": {
            "data_science": f"Científico de Datos con {exp_years} años de experiencia en machine learning y análisis de datos. Apasionado por la inteligencia artificial y el procesamiento del lenguaje natural.",
            "backend": f"Desarrollador Backend con {exp_years} años de experiencia en diseño de arquitecturas distribuidas y APIs RESTful. Experto en desarrollo de microservicios.",
            "frontend": f"Desarrollador Frontend con {exp_years} años de experiencia en interfaces modernas y reactivas. Especializado en frameworks JavaScript.",
            "devops": f"Ingeniero DevOps con {exp_years} años de experiencia en automatización de infraestructura cloud e integración continua.",
            "management": f"Gerente de Proyectos IT con {exp_years} años de experiencia liderando equipos técnicos y gestionando proyectos ágiles.",
        }
    }
    return profiles.get(lang, profiles["fr"]).get(domain, profiles[lang]["backend"])


def _generate_education(lang, level):
    year_end = random.randint(2012, 2024)
    year_start = year_end - random.choice([2, 3, 5])

    if lang == "fr":
        uni = random.choice(UNIVERSITIES_FR)
        levels = {
            "bac": f"Baccalauréat Scientifique — Lycée Jean Moulin, {year_end}",
            "licence": f"Licence Informatique — {uni}, {year_start}-{year_end}",
            "master": f"Master Informatique, spécialité Intelligence Artificielle — {uni}, {year_start}-{year_end}",
            "ingénieur": f"Diplôme d'Ingénieur en Informatique — {uni}, {year_start}-{year_end}",
            "phd": f"Doctorat en Informatique — {uni}, {year_start}-{year_end}\nThèse : « Applications du deep learning en traitement du langage naturel »",
        }
    elif lang == "en":
        uni = random.choice(UNIVERSITIES_EN)
        levels = {
            "bac": f"High School Diploma — International School, {year_end}",
            "licence": f"Bachelor of Science in Computer Science — {uni}, {year_start}-{year_end}",
            "master": f"Master of Science in Artificial Intelligence — {uni}, {year_start}-{year_end}",
            "ingénieur": f"Master of Engineering in Computer Science — {uni}, {year_start}-{year_end}",
            "phd": f"PhD in Computer Science — {uni}, {year_start}-{year_end}\nThesis: \"Deep Learning Applications in Natural Language Processing\"",
        }
    else:
        uni = random.choice(UNIVERSITIES_ES)
        levels = {
            "bac": f"Bachillerato — Instituto Técnico, {year_end}",
            "licence": f"Grado en Ingeniería Informática — {uni}, {year_start}-{year_end}",
            "master": f"Máster en Inteligencia Artificial — {uni}, {year_start}-{year_end}",
            "ingénieur": f"Ingeniería Superior en Informática — {uni}, {year_start}-{year_end}",
            "phd": f"Doctorado en Ciencias de la Computación — {uni}, {year_start}-{year_end}",
        }
    return levels.get(level, levels["master"])


def _generate_experience(lang, domain, exp_years):
    entries = []
    current_year = 2025
    remaining = exp_years

    while remaining > 0:
        duration = min(remaining, random.randint(1, 4))
        end_year = current_year
        start_year = end_year - duration

        company = random.choice(COMPANIES)
        skills_used = random.sample(SKILLS_POOL.get(domain, SKILLS_POOL["backend"]), min(4, len(SKILLS_POOL.get(domain, []))))

        if lang == "fr":
            titles = {
                "data_science": random.choice(["Data Scientist", "ML Engineer", "Analyste Data", "Ingénieur IA"]),
                "backend": random.choice(["Développeur Backend", "Ingénieur Logiciel", "Développeur Python/Java"]),
                "frontend": random.choice(["Développeur Frontend", "Développeur React/Angular"]),
                "devops": random.choice(["Ingénieur DevOps", "Ingénieur Cloud", "SRE"]),
                "management": random.choice(["Chef de Projet", "Product Owner", "Scrum Master"]),
            }
            title = titles.get(domain, "Développeur")
            entry = (
                f"{title} — {company}\n"
                f"{start_year} – {'Présent' if end_year == 2025 else end_year}\n"
                f"• Développement et maintenance de solutions basées sur {', '.join(skills_used[:3])}\n"
                f"• Collaboration avec des équipes internationales en méthodologie Agile\n"
                f"• Amélioration des performances du système de {random.randint(15, 60)}%"
            )
        elif lang == "en":
            titles = {
                "data_science": random.choice(["Data Scientist", "ML Engineer", "AI Researcher"]),
                "backend": random.choice(["Backend Developer", "Software Engineer", "Platform Engineer"]),
                "frontend": random.choice(["Frontend Developer", "UI Engineer"]),
                "devops": random.choice(["DevOps Engineer", "Cloud Engineer", "SRE"]),
                "management": random.choice(["Project Manager", "Product Owner", "Scrum Master"]),
            }
            title = titles.get(domain, "Developer")
            entry = (
                f"{title} — {company}\n"
                f"{start_year} – {'Present' if end_year == 2025 else end_year}\n"
                f"• Developed and maintained solutions using {', '.join(skills_used[:3])}\n"
                f"• Collaborated with international teams using Agile methodology\n"
                f"• Improved system performance by {random.randint(15, 60)}%"
            )
        else:
            title = random.choice(["Desarrollador", "Ingeniero de Software", "Científico de Datos"])
            entry = (
                f"{title} — {company}\n"
                f"{start_year} – {'Presente' if end_year == 2025 else end_year}\n"
                f"• Desarrollo y mantenimiento de soluciones con {', '.join(skills_used[:3])}\n"
                f"• Colaboración con equipos internacionales en metodología Agile\n"
                f"• Mejora del rendimiento del sistema en {random.randint(15, 60)}%"
            )

        entries.append(entry)
        current_year = start_year
        remaining -= duration

    return "\n\n".join(entries)


def _generate_languages(lang):
    if lang == "fr":
        langs = ["Français (natif)", f"Anglais ({'courant' if random.random() > 0.3 else 'intermédiaire'})"]
        if random.random() > 0.6:
            langs.append(random.choice(["Arabe (natif)", "Espagnol (intermédiaire)", "Allemand (notions)", "Chinois (notions)"]))
    elif lang == "en":
        langs = ["English (native)", f"French ({'fluent' if random.random() > 0.5 else 'intermediate'})"]
        if random.random() > 0.6:
            langs.append(random.choice(["Spanish (intermediate)", "German (basic)", "Mandarin (basic)", "Arabic (native)"]))
    else:
        langs = ["Español (nativo)", f"Inglés ({'avanzado' if random.random() > 0.3 else 'intermedio'})"]
        if random.random() > 0.5:
            langs.append("Francés (básico)")
    return ", ".join(langs)


def _generate_interests(lang):
    fr = ["lecture", "randonnée", "photographie", "musique", "open source", "hackathons", "voyages", "cuisine", "échecs", "football"]
    en = ["reading", "hiking", "photography", "music", "open source", "hackathons", "travel", "cooking", "chess", "soccer"]
    es = ["lectura", "senderismo", "fotografía", "música", "código abierto", "hackathons", "viajes", "cocina", "ajedrez", "fútbol"]
    pool = {"fr": fr, "en": en, "es": es}
    items = random.sample(pool.get(lang, fr), k=random.randint(3, 5))
    return ", ".join(items)


def generate_cv(lang: str = "fr", domain: str = None) -> dict:
    """Génère un CV synthétique complet."""
    if domain is None:
        domain = random.choice(list(SKILLS_POOL.keys()))

    if lang == "fr":
        first = random.choice(FIRST_NAMES_FR)
        last = random.choice(LAST_NAMES_FR)
    elif lang == "en":
        first = random.choice(FIRST_NAMES_EN)
        last = random.choice(LAST_NAMES_EN)
    else:
        first = random.choice(FIRST_NAMES_ES)
        last = random.choice(LAST_NAMES_ES)

    name = f"{first} {last}"
    email = f"{first.lower()}.{last.lower().replace(' ', '')}@{'gmail.com' if random.random() > 0.5 else 'outlook.com'}"
    phone = _random_phone(lang)

    education = random.choices(EDUCATION_LEVELS, weights=EDUCATION_WEIGHTS, k=1)[0]
    exp_years = random.choices(
        [1, 2, 3, 5, 7, 10, 15],
        weights=[0.1, 0.15, 0.2, 0.25, 0.15, 0.1, 0.05],
        k=1
    )[0]

    # Compétences : core domain + quelques random
    domain_skills = random.sample(
        SKILLS_POOL[domain],
        k=min(random.randint(5, 10), len(SKILLS_POOL[domain]))
    )
    # Ajouter quelques skills d'autres domaines
    other_domain = random.choice([d for d in SKILLS_POOL if d != domain])
    extra_skills = random.sample(SKILLS_POOL[other_domain], k=random.randint(1, 3))
    all_skills = list(set(domain_skills + extra_skills))

    template = {"fr": CV_TEMPLATE_FR, "en": CV_TEMPLATE_EN, "es": CV_TEMPLATE_ES}

    cv_text = template.get(lang, CV_TEMPLATE_FR).format(
        name=name,
        email=email,
        phone=phone,
        profile=_generate_profile(lang, domain, exp_years),
        education=_generate_education(lang, education),
        experience=_generate_experience(lang, domain, exp_years),
        skills=", ".join(all_skills),
        languages=_generate_languages(lang),
        interests=_generate_interests(lang),
    )

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "raw_text": cv_text.strip(),
        "lang": lang,
        "domain": domain,
        "skills": all_skills,
        "experience_years": exp_years,
        "education_level": education,
    }


def generate_dataset(n_candidates: int = 40) -> list:
    """Génère un dataset complet de CVs multilingues."""
    candidates = []
    lang_dist = {"fr": 0.50, "en": 0.35, "es": 0.15}

    for i in range(n_candidates):
        lang = random.choices(
            list(lang_dist.keys()),
            weights=list(lang_dist.values()),
            k=1
        )[0]
        cv = generate_cv(lang=lang)
        cv["id"] = i + 1
        candidates.append(cv)

    return candidates


def generate_job_offers() -> list:
    """Génère des offres d'emploi type."""
    return [
        {
            "title": "Data Scientist Senior — NLP & Computer Vision",
            "description": (
                "Nous recherchons un Data Scientist Senior pour rejoindre notre équipe IA. "
                "Vous serez responsable du développement de modèles de machine learning pour "
                "le traitement du langage naturel et la vision par ordinateur. Vous travaillerez "
                "sur des projets innovants impliquant des transformers (BERT, GPT), du deep learning "
                "avec TensorFlow/PyTorch, et de l'analyse de données à grande échelle avec Spark. "
                "Expérience requise en Python, SQL, et méthodologie Agile. Le candidat idéal a "
                "une formation en informatique ou statistiques et au moins 3 ans d'expérience "
                "en data science appliquée."
            ),
            "required_skills": ["python", "tensorflow", "pytorch", "nlp", "sql",
                                "machine learning", "deep learning", "pandas", "git"],
            "min_experience": 3,
            "min_education": "master",
            "language": "fr",
        },
        {
            "title": "Full Stack Developer — React & Python",
            "description": (
                "We are looking for a Full Stack Developer to join our growing engineering team. "
                "You will design and implement scalable web applications using React on the frontend "
                "and Python (Django/Flask) on the backend. Experience with REST APIs, PostgreSQL, "
                "Docker, and CI/CD pipelines is required. Knowledge of cloud platforms (AWS/GCP) "
                "is a plus. The ideal candidate has a Bachelor's degree or higher in Computer Science "
                "and at least 2 years of professional experience."
            ),
            "required_skills": ["python", "javascript", "react", "django", "flask",
                                "postgresql", "docker", "rest", "api", "git", "html", "css"],
            "min_experience": 2,
            "min_education": "licence",
            "language": "en",
        },
        {
            "title": "Ingénieur DevOps Cloud — AWS/Kubernetes",
            "description": (
                "Poste d'Ingénieur DevOps pour notre département infrastructure cloud. "
                "Missions : automatisation des déploiements, gestion d'infrastructure as code "
                "avec Terraform, orchestration de conteneurs Kubernetes sur AWS. "
                "Maîtrise de Docker, Jenkins, CI/CD, monitoring et Linux requise. "
                "Expérience minimum de 4 ans en environnement production. "
                "Formation ingénieur ou master en informatique souhaitée."
            ),
            "required_skills": ["docker", "kubernetes", "aws", "terraform", "jenkins",
                                "ci/cd", "linux", "python", "bash", "git"],
            "min_experience": 4,
            "min_education": "master",
            "language": "fr",
        },
        {
            "title": "Gerente de Proyectos IT — Transformación Digital",
            "description": (
                "Buscamos un Gerente de Proyectos IT para liderar iniciativas de transformación "
                "digital. Responsabilidades incluyen gestión de equipos técnicos, planificación "
                "de proyectos ágiles (Scrum/Kanban), comunicación con stakeholders y seguimiento "
                "de KPIs. Se requiere experiencia en liderazgo de equipos, metodologías ágiles, "
                "y conocimiento de herramientas de gestión de proyectos. Mínimo 5 años de experiencia "
                "y título de maestría."
            ),
            "required_skills": ["agile", "scrum", "leadership", "project management",
                                "communication", "teamwork", "problem solving"],
            "min_experience": 5,
            "min_education": "master",
            "language": "es",
        },
    ]


def save_dataset_to_files(candidates: list, jobs: list):
    """Sauvegarde les données dans des fichiers texte."""
    os.makedirs(CV_DIR, exist_ok=True)
    os.makedirs(JOBS_DIR, exist_ok=True)

    for cv in candidates:
        filename = f"cv_{cv['id']:03d}_{cv['name'].replace(' ', '_')}.txt"
        filepath = os.path.join(CV_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(cv["raw_text"])

    for i, job in enumerate(jobs, start=1):
        filename = f"job_{i:02d}_{job['title'][:40].replace(' ', '_').replace('/', '-')}.json"
        filepath = os.path.join(JOBS_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(job, f, indent=2, ensure_ascii=False)

    print(f"[Dataset] {len(candidates)} CVs sauvegardés dans {CV_DIR}")
    print(f"[Dataset] {len(jobs)} offres sauvegardées dans {JOBS_DIR}")


if __name__ == "__main__":
    random.seed(42)
    candidates = generate_dataset(40)
    jobs = generate_job_offers()
    save_dataset_to_files(candidates, jobs)
    print("\nDataset généré avec succès !")
    print(f"  - Langues : {dict((lang, sum(1 for c in candidates if c['lang'] == lang)) for lang in ['fr', 'en', 'es'])}")
    print(f"  - Domaines : {dict((d, sum(1 for c in candidates if c['domain'] == d)) for d in set(c['domain'] for c in candidates))}")
