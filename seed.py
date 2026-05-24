"""Load demo data: python reset_db.py && python seed.py"""

from app import create_app
from app.extensions import db
from app.models import Comment, Connection, Problem, ProblemReaction, User


def seed():
    app = create_app()
    with app.app_context():
        if User.query.filter_by(username="alice").first():
            print("Already seeded.")
            return

        alice = User(
            username="alice",
            email="alice@example.com",
            first_name="Alice",
            last_name="Chen",
            location="San Francisco, CA",
            domain="Logistics",
            is_technical=False,
            experience="8 years freight brokerage ops. 2x startup PM.",
            education="BS Supply Chain, Penn State",
            bio="Operator validating B2B problems.",
            is_subscriber=True,
        )
        alice.set_password("password123")

        bob = User(
            username="bob",
            email="bob@example.com",
            first_name="Bob",
            last_name="Patel",
            location="Austin, TX",
            domain="Healthcare",
            is_technical=True,
            experience="Staff engineer → founder. Built scheduling APIs.",
            education="MS CS, UT Austin",
            is_subscriber=True,
        )
        bob.set_password("password123")

        carol = User(
            username="carol",
            email="carol@example.com",
            first_name="Carol",
            last_name="Nguyen",
            location="New York, NY",
            domain="Startups",
            is_technical=False,
            experience="Community lead at founder house.",
            education="BA Economics, NYU",
        )
        carol.set_password("password123")

        db.session.add_all([alice, bob, carol])
        db.session.flush()

        p1 = Problem(
            title="Freight brokers lose 4+ hours weekly reconciling rate confirmations against their TMS",
            domain="Logistics",
            body="""Mid-size US freight brokers ($10M–$100M revenue) receive rate confirmations as PDFs and emails.

Ops staff manually cross-check each document against their TMS before invoicing. Monday backlogs of 50–200 docs take 15–30 min each, with 3–8% error rates causing chargebacks.

Generic OCR fails on accessorials, detention, and fuel surcharges.""",
            pain_level=9,
            tags="b2b, logistics, operations, freight",
            author=alice,
        )
        p2 = Problem(
            title="Dental practices cannot tell which no-shows are recoverable versus chronic",
            domain="Healthcare",
            body="""Independent dental practices (3–8 chairs) lose 8–12% of appointments to no-shows.

Front desks use identical reminder cadence for all patients. No signal for which no-shows to recover vs chronic issues. $3k–$8k monthly leakage per location.""",
            pain_level=7,
            tags="healthcare, smb, scheduling",
            author=bob,
        )
        db.session.add_all([p1, p2])
        db.session.flush()

        db.session.add(Comment(problem=p1, author=bob, body="Very specific ICP. Would pay if you narrow to LTL-only wedge first."))
        db.session.add(Comment(problem=p2, author=carol, body="Clear revenue framing. Test $99 vs $30/mo willingness."))
        db.session.add(ProblemReaction(problem=p1, user=bob, value=1))
        db.session.add(ProblemReaction(problem=p1, user=carol, value=1))
        db.session.add(Connection(requester=bob, recipient=alice, problem=p1, status="accepted", message="Worked in logistics tech — happy to explore."))

        db.session.commit()
        print("Seeded: alice, bob, carol (password: password123)")
        print("http://127.0.0.1:8080")


if __name__ == "__main__":
    seed()
