from app.core.database import get_db
with get_db() as conn:
    print('--- demo_learner concepts ---')
    rows = conn.execute("SELECT concept, confidence_score FROM skill_profile WHERE learner_id = 'demo_learner'").fetchall()
    for r in rows:
        print(dict(r))
