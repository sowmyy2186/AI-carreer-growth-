"""
roadmap.py
----------
Generates a simple week-by-week learning roadmap from a list of
missing skills. Each missing skill becomes the focus of one week.
Two extra "soft" weeks (Projects, Interview Preparation) are appended
at the end so the roadmap mirrors a realistic job-preparation plan.
"""


def generate_roadmap(missing_skills):
    """
    Build a week-by-week roadmap.

    Parameters
    ----------
    missing_skills : list[str]
        Skills the user still needs to learn, ideally already ordered
        from foundational -> advanced.

    Returns
    -------
    list[dict] each with keys: week_number, topic
    """
    roadmap = []
    week = 1

    for skill in missing_skills:
        roadmap.append({"week_number": week, "topic": f"Learn {skill}"})
        week += 1

    # Always add a short practical wrap-up phase.
    wrap_up = ["Build Portfolio Projects", "Resume Building",
               "Interview Preparation", "Apply for Jobs"]
    for topic in wrap_up:
        roadmap.append({"week_number": week, "topic": topic})
        week += 1

    return roadmap
