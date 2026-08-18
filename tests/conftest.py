import pytest
from sqlalchemy.orm import sessionmaker

from decision_intelligence.db.models import Base
from decision_intelligence.db.seed import seed_database
from decision_intelligence.db.session import make_engine


@pytest.fixture()
def db(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        seed_database(session)
        yield session
