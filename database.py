import csv
from decimal import Decimal
from pathlib import Path

from sqlalchemy import create_engine, func, insert, select
from sqlalchemy.orm import Session, sessionmaker

from models import Album, Artist, Base, Genre, InvoiceLine, Playlist, Track, playlist_track

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "chinook.db"

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)


def _read_csv(filename: str) -> list[dict[str, str]]:
    with (DATA_DIR / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def init_db(reset: bool = False) -> None:
    """Crée les tables et importe les 7 fichiers CSV si la base est vide."""
    if reset:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        if session.scalar(select(func.count(Artist.artist_id))):
            return

        session.add_all(
            Artist(artist_id=int(r["artist_id"]), name=r["name"])
            for r in _read_csv("artists.csv")
        )
        session.add_all(
            Album(
                album_id=int(r["album_id"]),
                title=r["title"],
                artist_id=int(r["artist_id"]),
            )
            for r in _read_csv("albums.csv")
        )
        session.add_all(
            Genre(genre_id=int(r["genre_id"]), name=r["name"])
            for r in _read_csv("genres.csv")
        )
        session.add_all(
            Track(
                track_id=int(r["track_id"]),
                name=r["name"],
                album_id=int(r["album_id"]),
                genre_id=int(r["genre_id"]),
                composer=r["composer"] or None,
                milliseconds=int(r["milliseconds"]),
                unit_price=Decimal(r["unit_price"]),
            )
            for r in _read_csv("tracks.csv")
        )
        session.add_all(
            Playlist(playlist_id=int(r["playlist_id"]), name=r["name"])
            for r in _read_csv("playlists.csv")
        )
        session.add_all(
            InvoiceLine(
                invoice_line_id=int(r["invoice_line_id"]),
                invoice_id=int(r["invoice_id"]),
                track_id=int(r["track_id"]),
                unit_price=Decimal(r["unit_price"]),
                quantity=int(r["quantity"]),
            )
            for r in _read_csv("invoice_line.csv")
        )
        session.execute(
            insert(playlist_track),
            [
                {
                    "playlist_id": int(r["playlist_id"]),
                    "track_id": int(r["track_id"]),
                }
                for r in _read_csv("playlist_track.csv")
            ],
        )
        session.commit()


def verify_counts(session: Session) -> dict[str, int]:
    """Retourne le nombre de lignes importées par table."""
    return {
        "artists": session.scalar(select(func.count(Artist.artist_id))) or 0,
        "albums": session.scalar(select(func.count(Album.album_id))) or 0,
        "genres": session.scalar(select(func.count(Genre.genre_id))) or 0,
        "tracks": session.scalar(select(func.count(Track.track_id))) or 0,
        "playlists": session.scalar(select(func.count(Playlist.playlist_id))) or 0,
        "playlist_track": session.scalar(select(func.count()).select_from(playlist_track)) or 0,
        "invoice_line": session.scalar(select(func.count(InvoiceLine.invoice_line_id))) or 0,
    }


if __name__ == "__main__":
    init_db(reset=True)
    with SessionLocal() as session:
        counts = verify_counts(session)
    for table, count in counts.items():
        print(f"{table}: {count}")
