from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import SessionLocal, init_db
from models import Album, Artist, Genre, InvoiceLine, Playlist, Track


# ---------------------------------------------------------------------------
# Bloc 1 : Requêtes simples, filtres, tris et premières agrégations (Q1 - Q5)
# ---------------------------------------------------------------------------


def q1_all_artists_alphabetical(session: Session) -> list[str]:
    """1. Liste de tous les artistes, par ordre alphabétique."""
    stmt = select(Artist.name).order_by(Artist.name.asc())
    return list(session.scalars(stmt))


def q2_artists_starting_with_a(session: Session) -> list[str]:
    """2. Artistes dont le nom commence par « A »."""
    stmt = (
        select(Artist.name)
        .where(Artist.name.startswith("A"))
        .order_by(Artist.name.asc())
    )
    return list(session.scalars(stmt))


def q3_top_10_longest_tracks(session: Session) -> list[tuple[str, float]]:
    """3. Les 10 morceaux les plus longs, avec leur nom et leur durée en minutes."""
    duration_min = (Track.milliseconds / 60000.0).label("duration_minutes")
    stmt = (
        select(Track.name, duration_min)
        .order_by(Track.milliseconds.desc())
        .limit(10)
    )
    return [(name, round(minutes, 2)) for name, minutes in session.execute(stmt)]


def q4_track_count_by_genre(session: Session) -> list[tuple[str, int]]:
    """4. Nombre de morceaux pour chaque genre, du plus fourni au moins fourni."""
    track_count = func.count(Track.track_id).label("track_count")
    stmt = (
        select(Genre.name, track_count)
        .join(Track, Genre.tracks)
        .group_by(Genre.genre_id, Genre.name)
        .order_by(track_count.desc())
    )
    return list(session.execute(stmt))


def q5_average_track_duration_minutes(session: Session) -> float:
    """5. Durée moyenne d'un morceau, en minutes."""
    stmt = select(func.avg(Track.milliseconds) / 60000.0)
    avg_minutes = session.scalar(stmt)
    return round(float(avg_minutes or 0.0), 2)


# ---------------------------------------------------------------------------
# Bloc 2 : Jointures simples et multi-tables (Q6 - Q9)
# ---------------------------------------------------------------------------


def q6_queen_albums(session: Session) -> list[str]:
    """6. Tous les albums de l'artiste « Queen »."""
    stmt = (
        select(Album.title)
        .join(Artist, Album.artist)
        .where(Artist.name == "Queen")
        .order_by(Album.title.asc())
    )
    return list(session.scalars(stmt))


def q7_top_10_artists_by_album_count(session: Session) -> list[tuple[str, int]]:
    """7. Les 10 artistes qui ont le plus d'albums, avec ce nombre."""
    album_count = func.count(Album.album_id).label("album_count")
    stmt = (
        select(Artist.name, album_count)
        .join(Album, Artist.albums)
        .group_by(Artist.artist_id, Artist.name)
        .order_by(album_count.desc(), Artist.name.asc())
        .limit(10)
    )
    return list(session.execute(stmt))


def q8_top_5_longest_albums(session: Session) -> list[tuple[str, float]]:
    """8. Les 5 albums les plus longs (somme des durées des morceaux, en minutes)."""
    total_ms = func.sum(Track.milliseconds).label("total_ms")
    stmt = (
        select(Album.title, total_ms / 60000.0)
        .join(Track, Album.tracks)
        .group_by(Album.album_id, Album.title)
        .order_by(total_ms.desc())
        .limit(5)
    )
    return [(title, round(minutes, 2)) for title, minutes in session.execute(stmt)]


def q9_iron_maiden_track_count(session: Session) -> int:
    """9. Nombre total de morceaux de l'artiste « Iron Maiden »."""
    stmt = (
        select(func.count(Track.track_id))
        .join(Album, Track.album)
        .join(Artist, Album.artist)
        .where(Artist.name == "Iron Maiden")
    )
    return session.scalar(stmt) or 0


# ---------------------------------------------------------------------------
# Bloc 3 : Relation Many-to-Many et calcul de revenus (Q10 - Q12)
# ---------------------------------------------------------------------------


def q10_brazilian_music_tracks(session: Session) -> list[str]:
    """10. Liste des morceaux de la playlist « Brazilian Music »."""
    stmt = (
        select(Track.name)
        .join(Playlist, Track.playlists)
        .where(Playlist.name == "Brazilian Music")
        .order_by(Track.name.asc())
    )
    return list(session.scalars(stmt))


def q11_top_5_genres_by_revenue(session: Session) -> list[tuple[str, float]]:
    """11. Les 5 genres qui rapportent le plus (unit_price * quantity)."""
    revenue = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenue")
    stmt = (
        select(Genre.name, revenue)
        .join(Track, Genre.tracks)
        .join(InvoiceLine, Track.invoice_lines)
        .group_by(Genre.genre_id, Genre.name)
        .order_by(revenue.desc())
        .limit(5)
    )
    return [(name, round(float(total), 2)) for name, total in session.execute(stmt)]


def q12_top_5_artists_by_revenue(session: Session) -> list[tuple[str, float]]:
    """12. Les 5 artistes qui rapportent le plus."""
    revenue = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenue")
    stmt = (
        select(Artist.name, revenue)
        .join(Album, Artist.albums)
        .join(Track, Album.tracks)
        .join(InvoiceLine, Track.invoice_lines)
        .group_by(Artist.artist_id, Artist.name)
        .order_by(revenue.desc())
        .limit(5)
    )
    return [(name, round(float(total), 2)) for name, total in session.execute(stmt)]


if __name__ == "__main__":
    init_db()
    with SessionLocal() as session:
        artists = q1_all_artists_alphabetical(session)
        print(f"Q1 ({len(artists)} artistes) - 5 premiers :", artists[:5])

        artists_a = q2_artists_starting_with_a(session)
        print(f"Q2 ({len(artists_a)} artistes en 'A') :", artists_a)

        print("Q3 (Top 10 morceaux les plus longs) :", q3_top_10_longest_tracks(session))
        print("Q4 (Morceaux par genre, top 5) :", q4_track_count_by_genre(session)[:5])
        print("Q5 (Durée moyenne en min) :", q5_average_track_duration_minutes(session))
        print("Q6 (Albums de Queen) :", q6_queen_albums(session))
        print("Q7 (Top 10 artistes par nb d'albums) :", q7_top_10_artists_by_album_count(session))
        print("Q8 (Top 5 albums les plus longs, min) :", q8_top_5_longest_albums(session))
        print("Q9 (Nb de morceaux d'Iron Maiden) :", q9_iron_maiden_track_count(session))

        brazilian = q10_brazilian_music_tracks(session)
        print(f"Q10 ({len(brazilian)} morceaux dans Brazilian Music) - 5 premiers :", brazilian[:5])

        print("Q11 (Top 5 genres par revenu) :", q11_top_5_genres_by_revenue(session))
        print("Q12 (Top 5 artistes par revenu) :", q12_top_5_artists_by_revenue(session))
