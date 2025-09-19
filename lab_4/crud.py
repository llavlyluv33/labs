from sqlalchemy.orm import Session
from models import User, Book, Booking


def add_user(session: Session, name: str, email: str):
    user = User(name=name, email=email)
    session.add(user)
    session.commit()
    return user


def add_book(session: Session, title: str, author: str, copies: int = 1):
    book = Book(title=title, author=author, copies_available=copies)
    session.add(book)
    session.commit()
    return book


def create_booking(session: Session, user_id: int, book_id: int):
    book = session.get(Book, book_id)
    if not book or book.copies_available <= 0:
        raise ValueError("Книга недоступна для бронирования")
    booking = Booking(user_id=user_id, book_id=book_id)
    book.copies_available -= 1
    session.add(booking)
    session.commit()
    return booking


def delete_booking(session: Session, booking_id: int):
    booking = session.get(Booking, booking_id)
    if not booking:
        raise ValueError("Бронирование не найдено")
    book = session.get(Book, booking.book_id)
    if book:
        book.copies_available += 1
    session.delete(booking)
    session.commit()
