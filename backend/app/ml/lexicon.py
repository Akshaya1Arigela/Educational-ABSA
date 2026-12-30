"""Aspect and sentiment lexicons used by the rule-based fallback predictor.

The same aspect vocabulary drives Bi-LSTM / BERT inference: for every aspect
mentioned in a review we build a (text, aspect) pair and classify its sentiment.
"""

from __future__ import annotations

ASPECT_KEYWORDS: dict[str, list[str]] = {
    "Faculty": [
        "faculty", "professor", "professors", "teacher", "teachers", "teaching",
        "mentor", "mentoring", "lecturer", "lecturers", "staff", "approachable",
        "guidance", "subject knowledge",
    ],
    "Academics": [
        "curriculum", "course", "courses", "syllabus", "exam", "exams",
        "examination", "examinations", "lecture", "lectures", "academic",
        "academics", "theory", "practical", "assignments", "workload", "learning",
        "subjects",
    ],
    "Placements": [
        "placement", "placements", "placement cell", "internship", "internships",
        "recruitment", "recruiter", "recruiters", "career", "package", "job",
        "jobs", "companies", "campus recruitment",
    ],
    "Infrastructure": [
        "infrastructure", "classroom", "classrooms", "laboratory", "laboratories",
        "lab", "labs", "building", "buildings", "campus facilities",
        "academic facilities", "equipment", "facilities", "maintenance",
    ],
    "Hostel": [
        "hostel", "hostels", "room", "rooms", "accommodation", "mess", "warden",
        "residence", "stay",
    ],
    "Campus Life": [
        "campus life", "club", "clubs", "event", "events", "extracurricular",
        "fest", "fests", "activity", "activities", "societies", "culture",
        "student life",
    ],
    "Canteen": [
        "canteen", "food", "menu", "cafeteria", "eat", "meals", "snacks",
        "refreshments",
    ],
    "Transportation": [
        "transport", "transportation", "bus", "buses", "commute", "commuting",
        "route", "routes", "connectivity",
    ],
    "Fees": [
        "fee", "fees", "tuition", "scholarship", "scholarships", "cost",
        "charges", "financial", "afford", "affordable", "payment",
    ],
}

POSITIVE_WORDS = {
    "good", "great", "excellent", "best", "amazing", "awesome", "fantastic",
    "wonderful", "helpful", "supportive", "useful", "clear", "clearly",
    "comfortable", "convenient", "reasonable", "satisfactory", "satisfied",
    "well", "maintained", "organized", "active", "variety", "opportunities",
    "knowledge", "strong", "improved", "friendly", "clean", "nice", "love",
    "enjoy", "recommended", "professional", "available", "balanced", "balance",
}

NEGATIVE_WORDS = {
    "bad", "poor", "worst", "terrible", "awful", "horrible", "difficult",
    "approach", "issue", "issues", "problem", "problems", "inconsistent",
    "outdated", "limited", "expand", "expanded", "improve", "improved",
    "upgrades", "upgrade", "burden", "high", "expensive", "delayed", "late",
    "crowded", "uncomfortable", "lack", "lacking", "missing", "weak", "slow",
    "frustrating", "disappointed", "complaint", "noise",
    "maintenance", "require", "requires", "need", "needs",
}

NEGATORS = {
    "not", "no", "never", "neither", "hardly", "barely", "doesn't", "don't",
    "didn't", "won't", "wouldn't", "couldn't", "shouldn't", "isn't", "aren't",
    "wasn't", "weren't", "without", "unfortunately", "however",
}

INTENSIFIERS = {"very", "really", "extremely", "quite", "highly", "too", "most"}

NEUTRAL_MARKERS = {
    "available", "include", "includes", "conduct", "conducts", "participate",
    "participate", "pay", "publishes", "organizes", "organise", "organize",
    "provide", "provides", "has", "have", "is", "are", "was", "were",
}
