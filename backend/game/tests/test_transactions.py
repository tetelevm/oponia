from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database_case import DatabaseTestCase
from database import with_commit
from db.models import Location


class ServiceTransactionTests(DatabaseTestCase):
    def test_service_and_commit_errors_roll_back_all_changes(self) -> None:
        failure = ValueError("Travel failed")
        for stage, error_type in (("service", ValueError), ("commit", IntegrityError)):
            with self.subTest(stage=stage):

                @with_commit
                def create_locations(session: Session) -> None:
                    session.add(Location(slug="forest", name="Forest"))
                    session.flush()
                    if stage == "service":
                        raise failure
                    session.add(Location(slug="invalid", name=""))

                with self.assertRaises(error_type) as raised:
                    create_locations(self.session)
                if stage == "service":
                    self.assertIs(raised.exception, failure)
                self.assertFalse(self.session.in_transaction())
                self.assertEqual(self.session.scalars(select(Location)).all(), [])
