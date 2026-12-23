def classify_text(text):
    t = text.lstrip().lower()
    if t.startswith("project:"):
        return "project"
    if t.startswith("skills"):
        return "skills"
    if t.startswith(("education", "certificate")):
        return "education"
    if t.startswith("experience"):
        return "experience"
    if t.startswith("candidate profile"):
        return "profile"
    return "other"


def from_strings(texts):
    return [{"type": classify_text(t), "text": t} for t in texts]


def texts_of(chunks):
    return [c["text"] for c in chunks]
