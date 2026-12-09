from decimal import Decimal
from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Classe de base pour tous les modèles ORM."""


playlist_track = Table(
    "playlist_track",
    Base.metadata,
    Column("playlist_id", ForeignKey("playlists.playlist_id"), primary_key=True),
    Column("track_id", ForeignKey("tracks.track_id"), primary_key=True),
)


class Artist(Base):
    __tablename__ = "artists"

    artist_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)

    albums: Mapped[list["Album"]] = relationship(back_populates="artist")

    def __repr__(self) -> str:
        return f"Artist(artist_id={self.artist_id!r}, name={self.name!r})"


class Album(Base):
    __tablename__ = "albums"

    album_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    artist_id: Mapped[int] = mapped_column(ForeignKey("artists.artist_id"), nullable=False)

    artist: Mapped["Artist"] = relationship(back_populates="albums")
    tracks: Mapped[list["Track"]] = relationship(back_populates="album")

    def __repr__(self) -> str:
        return f"Album(album_id={self.album_id!r}, title={self.title!r})"


class Genre(Base):
    __tablename__ = "genres"

    genre_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)

    tracks: Mapped[list["Track"]] = relationship(back_populates="genre")

    def __repr__(self) -> str:
        return f"Genre(genre_id={self.genre_id!r}, name={self.name!r})"


class Track(Base):
    __tablename__ = "tracks"

    track_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    album_id: Mapped[int] = mapped_column(ForeignKey("albums.album_id"), nullable=False)
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.genre_id"), nullable=False)
    composer: Mapped[str | None] = mapped_column(String, nullable=True)
    milliseconds: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    album: Mapped["Album"] = relationship(back_populates="tracks")
    genre: Mapped["Genre"] = relationship(back_populates="tracks")
    playlists: Mapped[list["Playlist"]] = relationship(
        secondary=playlist_track, back_populates="tracks"
    )
    invoice_lines: Mapped[list["InvoiceLine"]] = relationship(back_populates="track")

    def __repr__(self) -> str:
        return f"Track(track_id={self.track_id!r}, name={self.name!r})"


class Playlist(Base):
    __tablename__ = "playlists"

    playlist_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)

    tracks: Mapped[list["Track"]] = relationship(
        secondary=playlist_track, back_populates="playlists"
    )

    def __repr__(self) -> str:
        return f"Playlist(playlist_id={self.playlist_id!r}, name={self.name!r})"


class InvoiceLine(Base):
    __tablename__ = "invoice_line"

    invoice_line_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[int] = mapped_column(Integer, nullable=False)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    track: Mapped["Track"] = relationship(back_populates="invoice_lines")

    def __repr__(self) -> str:
        return (
            f"InvoiceLine(invoice_line_id={self.invoice_line_id!r}, "
            f"track_id={self.track_id!r}, quantity={self.quantity!r})"
        )
