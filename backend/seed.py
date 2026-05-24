"""Run from backend/: PYTHONPATH=. python seed.py"""

from app.auth_utils import hash_password
from app.database import SessionLocal, engine, Base
from app.models import Comment, Connection, Problem, ProblemReaction, User


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(User).filter_by(username="alice").first():
        print("Already seeded")
        db.close()
        return

    alice = User(
        username="alice",
        email="alice@example.com",
        password_hash=hash_password("password123"),
        first_name="Alice",
        last_name="Chen",
        linkedin_url="https://linkedin.com/in/alicechen",
        location="San Francisco, CA",
        industry="Logistics",
        is_technical=False,
        experience="8 years freight brokerage ops.",
        education="BS Supply Chain, Penn State",
    )
    bob = User(
        username="bob",
        email="bob@example.com",
        password_hash=hash_password("password123"),
        first_name="Bob",
        last_name="Patel",
        linkedin_url="https://linkedin.com/in/bobpatel",
        location="Austin, TX",
        industry="Healthcare",
        is_technical=True,
        experience="Staff engineer, scheduling APIs.",
        education="MS CS, UT Austin",
    )
    db.add_all([alice, bob])
    db.flush()

    p1 = Problem(
        title="Freight brokers lose hours reconciling rate confirmations against TMS",
        industry="Logistics",
        body="Mid-size brokers manually cross-check PDF rate cons against TMS. Monday backlogs cause chargebacks.",
        pain_level=9,
        tags="b2b, logistics",
        author_id=alice.id,
    )
    db.add(p1)
    db.flush()
    db.add(Comment(problem_id=p1.id, author_id=bob.id, body="Very specific ICP."))
    db.add(ProblemReaction(problem_id=p1.id, user_id=bob.id, value=1))
    db.add(
        Connection(
            requester_id=bob.id,
            recipient_id=alice.id,
            problem_id=p1.id,
            status="accepted",
        )
    )
    db.commit()
    db.close()
    print("Seeded alice/bob — password123")


if __name__ == "__main__":
    seed()
