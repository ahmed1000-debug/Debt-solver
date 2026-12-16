"""Reset and re-seed the demo user, then Omar's demo debts.

Run:  docker compose exec backend python -m app.seed.run_seed
"""
import importlib

from app.core.db import Base, SessionLocal, engine, import_all_models
from app.seed.demo_user import DEMO_EMAIL, DEMO_PASSWORD, seed_demo_user


def seed_debts(db, user_id: int) -> None:
    try:
        module = importlib.import_module("app.seed.demo_debts")
    except ModuleNotFoundError as e:
        if e.name == "app.seed.demo_debts":
            print("demo_debts.py not there yet (Omar), skipping debts.")
            return
        raise
    # Omar: expose seed_demo_debts(db, user_id) in demo_debts.py.
    fn = getattr(module, "seed_demo_debts", None) or getattr(module, "run", None)
    if fn is None:
        print("demo_debts.py has no seed_demo_debts(db, user_id), skipping debts.")
        return
    fn(db, user_id)
    print("Demo debts seeded.")


def main() -> None:
    import_all_models()
    Base.metadata.create_all(bind=engine)  # safe if tables already exist
    with SessionLocal() as db:
        user = seed_demo_user(db)
        print(f"Demo user ready: id={user.id} email={DEMO_EMAIL} password={DEMO_PASSWORD}")
        seed_debts(db, user.id)


if __name__ == "__main__":
    main()
