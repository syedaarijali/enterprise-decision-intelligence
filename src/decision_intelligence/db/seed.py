import random
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Base, Customer, KnowledgeDocument, Product, Sale, SupportTicket
from .session import engine


def seed_database(db: Session, seed: int = 42) -> None:
    if db.scalar(select(func.count(Customer.id))):
        return
    rng = random.Random(seed)
    products = [
        Product(sku="HOME-100", name="Aero Coffee Maker", category="Home", price=149, unit_cost=62),
        Product(
            sku="ELEC-210", name="Pulse Headphones", category="Electronics", price=199, unit_cost=88
        ),
        Product(
            sku="FIT-310", name="Stride Fitness Watch", category="Fitness", price=249, unit_cost=105
        ),
        Product(sku="HOME-120", name="Luma Desk Lamp", category="Home", price=89, unit_cost=34),
    ]
    db.add_all(products)
    customers = []
    for idx in range(360):
        country = ["DE", "FR", "NL", "GB"][idx % 4]
        customers.append(
            Customer(
                country=country,
                segment=["consumer", "professional"][idx % 2],
                created_at=date(2024, 1, 1) + timedelta(days=idx),
            )
        )
    db.add_all(customers)
    db.flush()
    # Fixed historical window keeps the demo reproducible. May is the incident month.
    months = [(2025, 3), (2025, 4), (2025, 5)]
    for year, month in months:
        for customer in customers:
            base_orders = 2 if customer.country == "DE" else 1
            if customer.country == "DE" and month == 5:
                base_orders = 1
            for n in range(base_orders):
                product = products[(customer.id + n + month) % len(products)]
                # German May checkout regression especially affected mobile-heavy electronics.
                if customer.country == "DE" and month == 5 and product.category == "Electronics":
                    continue
                day = 1 + ((customer.id * 7 + n) % 27)
                discount = 0.10 if month == 4 and customer.country == "DE" else 0.03
                returned = int(customer.country == "DE" and month == 5 and rng.random() < 0.18)
                db.add(
                    Sale(
                        order_date=date(year, month, day),
                        customer_id=customer.id,
                        product_id=product.id,
                        quantity=1 + (customer.id % 2),
                        unit_price=product.price,
                        discount=discount,
                        returned=returned,
                    )
                )
    de_customers = [c for c in customers if c.country == "DE"]
    for idx in range(45):
        c = de_customers[idx % len(de_customers)]
        is_may = idx < 34
        db.add(
            SupportTicket(
                created_at=date(2025, 5 if is_may else 4, 1 + idx % 27),
                customer_id=c.id,
                category="checkout" if is_may else "delivery",
                sentiment="negative" if is_may else "neutral",
                subject="Payment page loops" if is_may else "Delivery status",
                body="On mobile Safari the 3-D Secure redirect returns me to the cart and I cannot pay."
                if is_may
                else "Where is my parcel?",
                resolution_hours=31 if is_may else 9,
            )
        )
    db.add_all(
        [
            KnowledgeDocument(
                title="DE checkout incident INC-1842",
                body="A May 3 release introduced a mobile Safari 3-D Secure redirect loop in Germany. Monitoring estimated checkout conversion down 18%. Hotfix scheduled for May 24.",
                tags="Germany,checkout,payments,incident",
                published_at=date(2025, 5, 18),
            ),
            KnowledgeDocument(
                title="German paid media change",
                body="German paid-search budget was reduced by 12% in May after April's promotion. Brand traffic remained stable; non-brand sessions declined.",
                tags="Germany,marketing,budget",
                published_at=date(2025, 5, 5),
            ),
            KnowledgeDocument(
                title="Returns policy",
                body="Returned orders are refunded in full and contribute no recognized revenue or gross profit in management reporting.",
                tags="finance,returns,policy",
                published_at=date(2025, 1, 10),
            ),
        ]
    )
    db.commit()


def main() -> None:
    Base.metadata.create_all(engine)
    from .session import SessionLocal

    with SessionLocal() as db:
        seed_database(db)
    print("Database initialized and seeded.")


if __name__ == "__main__":
    main()
