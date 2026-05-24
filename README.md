# ProblemForge

A subscription-based community for **problem statements** — not solution pitches. Members post real pains, get structured critiques (strengths / weaknesses / suggestions), and find collaborators.

Built with **Python**, **Flask**, and **SQLite**.

## Features

- **Problem statements** — title, summary, full description, ICP, pain level (1–10), tags, status
- **Structured critiques** — forces thoughtful feedback instead of drive-by comments
- **Collaboration** — request to collaborate; authors accept or decline
- **Subscription gating** — free users browse + 3 critiques; Pro subscribers post, collaborate, and critique unlimited
- **Demo billing** — one-click subscribe (replace with Stripe for production)

## Quick start

```bash
cd problem_statement_community
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # optional: set SECRET_KEY
python seed.py             # demo users & sample problems
python run.py
```

Open **http://127.0.0.1:8080** (not port 5000 — on Mac, port 5000 is often used by AirPlay and shows a 403 error).

### Demo accounts

| User  | Password     | Role        |
|-------|--------------|-------------|
| alice | password123  | Subscriber  |
| bob   | password123  | Subscriber  |
| carol | password123  | Free (3 critiques) |

## Project structure

```
app/
  models.py      # User, Problem, Critique, Collaboration
  forms.py       # WTForms
  routes/        # auth, problems, billing, main
  templates/     # Jinja2 UI
  static/css/    # Styles
run.py           # Dev server
seed.py          # Sample data
```

## Production notes

1. Set a strong `SECRET_KEY` in `.env`
2. Replace demo subscribe in `app/routes/billing.py` with [Stripe Checkout](https://stripe.com/docs/checkout)
3. Use PostgreSQL: `DATABASE_URL=postgresql://...`
4. Deploy with gunicorn: `gunicorn -w 4 'run:app'`

## License

MIT
