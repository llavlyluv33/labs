

def test_models_shape():
    assert hasattr(models, "User")
    assert hasattr(models, "Book")
    assert hasattr(models, "Booking")

    u = models.User(name="Alice", email="alice@example.com")
    b = models.Book(title="Clean Code", author="Robert C. Martin", copies_available=2)
    bk = models.Booking(user=u, book=b)
    assert u.name == "Alice"
    assert u.email == "alice@example.com"
    assert b.title.startswith("Clean")
    assert isinstance(bk.booking_date, date)


def test_add_user_creates_record(session):
    user = crud.add_user(session, name="Bogdan", email="bogdan@example.com")
    assert getattr(user, "id", None) is not None
    again = session.get(models.User, user.id)
    assert again is not None
    assert again.email == "bogdan@example.com"


def test_add_user_unique_email(session):
    crud.add_user(session, name="Carol", email="carol@example.com")
    with pytest.raises(Exception):
        crud.add_user(session, name="Caroline", email="carol@example.com")


def test_add_book_creates_record_and_copies(session):
    book = crud.add_book(session, title="Refactoring", author="Martin Fowler", copies=3)
    assert getattr(book, "id", None) is not None
    assert book.copies_available == 3
    # read-back
    again = session.get(models.Book, book.id)
    assert again.title == "Refactoring"


def test_create_booking_decrements_copies_and_sets_date(session):
    user = crud.add_user(session, "Dave", "dave@example.com")
    book = crud.add_book(session, "DDD", "Eric Evans", copies=1)
    booking = crud.create_booking(session, user_id=user.id, book_id=book.id)
    got = session.get(models.Book, book.id)
    assert got.copies_available == 0
    assert getattr(booking, "id", None) is not None
    assert isinstance(booking.booking_date, date)


def test_create_booking_fails_when_no_copies(session):
    user = crud.add_user(session, "Eve", "eve@example.com")
    book = crud.add_book(session, "Patterns", "GoF", copies=0)
    with pytest.raises(Exception):
        crud.create_booking(session, user_id=user.id, book_id=book.id)


def test_delete_booking_restores_copies(session):
    user = crud.add_user(session, "Frank", "frank@example.com")
    book = crud.add_book(session, "TDD", "Kent Beck", copies=1)
    booking = crud.create_booking(session, user_id=user.id, book_id=book.id)

    assert session.get(models.Book, book.id).copies_available == 0

    crud.delete_booking(session, booking_id=booking.id)
    assert session.get(models.Book, book.id).copies_available == 1

    assert session.get(models.Booking, booking.id) is None


def test_delete_booking_nonexistent(session):
    with pytest.raises(ValueError):
        crud.delete_booking(session, booking_id=999999)
