import json
import re

from collections import Counter
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from job_market.db import engine
from job_market.extraction import SKILLS_DIR, extract_skills, load_patterns
from job_market.models import Job

def discover(min_jobs: int = 3) -> dict[str, dict[str, int]]:
    patterns = load_patterns()
    domain_of, known = {}, set()

    for path in SKILLS_DIR.glob("*.json"):
        for name, aliases in json.loads(path.read_text(encoding="utf-8")).items():
            domain_of[name] = path.stem
            known.update(word.casefold() for word in [name, *aliases])

    counts = Counter()
    with Session(engine) as session:
        for job in session.scalars(select(Job)):
            found = set()

            for sentence in re.split(r"[.;:!?]\s|n", job.description):
                domains = Counter(domain_of[s] for s in extract_skills(sentence, patterns))

                if not domains or domains.most_common(1)[0][1] < 2:
                    continue

                domain = domains.most_common(1)[0][0]
                for part in re.split(r",|/|\(|\)|\band\b|\bor\b", sentence):
                    word = part.strip()
                    if re.fullmatch(r"[A-Z][\w+#.]{1, 25}", word):
                        if word.casefold() not in known:
                            found.add((domain, word))

            counts.update(found)

    result = {}
    for (domain, word), total in counts.most_common():
        if total >= min_jobs:
            result.setdefault(domain, {})[word] = total
    
    return result

if __name__ == "__main__":
    output = json.dumps(discover(), indent=2)
    Path("candidates.json").write_text(output, encoding="utf-8")
    print(output)