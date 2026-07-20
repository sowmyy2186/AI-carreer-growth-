"""
skill_detector.py
------------------
This module contains the "AI logic" of the project: comparing a user's
current skills against the skills required for their target career and
producing matched skills, missing skills, a completion percentage and a
career readiness score.

No external/paid AI API is used - this is a transparent, rule-based
comparison, which is perfectly fine (and easy to explain in a viva/demo)
for a final-year mini project.
"""


def detect_skill_gap(user_skills, required_skills):
    """
    Compare the skills a user already has against the skills required
    for their chosen career.

    Parameters
    ----------
    user_skills : list[str]
        Skills the user has added to their profile.
    required_skills : list[str]
        Skills required for the target career.

    Returns
    -------
    dict with keys:
        matched_skills   -> list of skills present in both sets
        missing_skills   -> list of required skills the user does not have
        extra_skills     -> list of user skills not required for this career
        completion_pct   -> % of required skills already matched (0-100)
        readiness_score  -> overall readiness score (0-100)
    """
    # Normalise case/whitespace so comparisons are not affected by
    # "python" vs "Python" vs " Python ".
    user_set = {s.strip().lower() for s in user_skills if s.strip()}
    required_set = {s.strip().lower() for s in required_skills if s.strip()}

    matched_lower = user_set & required_set
    missing_lower = required_set - user_set
    extra_lower = user_set - required_set

    # Map back to the "nicely cased" original names for display purposes.
    def restore_case(lower_set, source_list):
        lookup = {s.strip().lower(): s.strip() for s in source_list}
        return [lookup[s] for s in lower_set if s in lookup]

    # Preserve the original order of required_skills (foundational skills
    # are listed first in our seed data) instead of sorting alphabetically,
    # so the generated roadmap teaches basics before advanced topics.
    def preserve_order(lower_set, source_list):
        seen = set()
        ordered = []
        for s in source_list:
            key = s.strip().lower()
            if key in lower_set and key not in seen:
                ordered.append(s.strip())
                seen.add(key)
        return ordered

    matched_skills = preserve_order(matched_lower, required_skills)
    missing_skills = preserve_order(missing_lower, required_skills)
    extra_skills = sorted(restore_case(extra_lower, user_skills))

    total_required = len(required_set) if required_set else 1
    completion_pct = round((len(matched_lower) / total_required) * 100, 1)

    # Readiness score rewards matched skills, and gives a small bonus for
    # extra/bonus skills the user brings, capped at 100.
    bonus = min(len(extra_lower) * 2, 10)
    readiness_score = min(100, round(completion_pct + bonus, 1))

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "completion_pct": completion_pct,
        "readiness_score": readiness_score,
    }
