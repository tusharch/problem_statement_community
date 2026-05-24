"""Load demo data: python seed.py"""

from app import create_app
from app.extensions import db
from app.models import Collaboration, Critique, Problem, User


def seed():
    app = create_app()
    with app.app_context():
        if User.query.filter_by(username="demo").first():
            print("Database already seeded.")
            return

        alice = User(username="alice", email="alice@example.com", bio="B2B operator, 2x founder")
        alice.set_password("password123")
        alice.is_subscriber = True

        bob = User(username="bob", email="bob@example.com", bio="Product designer")
        bob.set_password("password123")
        bob.is_subscriber = True

        carol = User(username="carol", email="carol@example.com")
        carol.set_password("password123")

        db.session.add_all([alice, bob, carol])
        db.session.flush()

        p1 = Problem(
            title="Freight brokers lose 4+ hours weekly reconciling rate confirmations",
            summary="Mid-size brokers manually match PDF rate cons against TMS loads; errors cause chargebacks.",
            body="""Freight brokers with 20–80 employees receive rate confirmations as PDFs and emails from carriers. 
Operations staff manually cross-check each document against their TMS (Transportation Management System) before invoicing.

The pain shows up every Monday: a backlog of 50–200 documents, 15–30 min each, with a 3–8% error rate that leads to disputed invoices and delayed cash collection. Existing OCR tools don't understand freight-specific fields (accessorials, fuel surcharges, detention).

Founders have tried generic document AI and Zapier workflows — neither handles the domain vocabulary or exception cases.""",
            who_has_it="Operations managers at US freight brokerages ($10M–$100M revenue)",
            pain_level=9,
            tags="b2b, logistics, operations",
            author=alice,
        )

        p2 = Problem(
            title="Dental practices can't tell which no-shows are recoverable vs structural",
            summary="Front desks blast reminders equally; high-value hygiene slots stay empty while low-value slots get over-reminded.",
            body="""Independent dental practices (3–8 chairs) lose 8–12% of appointments to no-shows. Front desk staff use the same reminder cadence for every patient.

They lack a simple signal for *which* no-shows are likely recoverable with a text vs which patients have chronic attendance issues. PMS vendors offer generic reminders but no prioritization layer tied to procedure value and patient history.

Practice managers report $3k–$8k monthly revenue leakage per location, but can't justify enterprise patient engagement suites.""",
            who_has_it="Office managers at independent dental practices in the US",
            pain_level=7,
            tags="healthcare, smb, scheduling",
            author=bob,
        )

        p3 = Problem(
            title="Seed-stage founders can't get honest problem validation without pitching solutions",
            summary="Online forums reward solution pitches; AI validators hallucinate TAM. Founders need critique on the problem itself.",
            body="""First-time founders post in r/startups and get advice on logos and tech stacks. Business idea generators output generic "Uber for X" concepts.

What they actually need: structured feedback on whether the problem is real, specific, and frequent — before building. Existing communities mix problem and solution threads, so critique drifts into feature suggestions.

A paid, problem-first community could filter for seriousness and keep threads focused on pain validation.""",
            who_has_it="Pre-seed and seed founders validating ideas before building",
            pain_level=8,
            tags="startups, community, validation",
            author=alice,
            status="collaborating",
        )

        db.session.add_all([p1, p2, p3])
        db.session.flush()

        db.session.add(
            Critique(
                problem=p1,
                author=bob,
                strength="Extremely specific ICP and workflow. Pain level is believable with chargebacks as proof.",
                weakness="Unclear whether brokers would pay vs hire another ops person. Need wedge: one lane (e.g. LTL only)?",
                suggestion="Interview 10 brokers on last chargeback dispute — quantify $ lost per error.",
            )
        )
        db.session.add(
            Critique(
                problem=p2,
                author=carol,
                strength="Clear revenue leakage framing per location. PMS gap is credible.",
                weakness="May be a feature of existing patient engagement tools rather than a standalone company.",
                suggestion="Test willingness to pay $99/mo vs $30/mo — sensitivity matters for SMB.",
            )
        )
        db.session.add(
            Collaboration(
                problem=p3,
                user=bob,
                message="I've built two community products and ran structured critique sessions at a founder house. Happy to help design the critique rubric and onboarding.",
                status="accepted",
            )
        )

        db.session.commit()
        print("Seeded demo users: alice, bob, carol (password: password123)")
        print("alice & bob are subscribers. Run: python run.py  →  http://127.0.0.1:8080")


if __name__ == "__main__":
    seed()
