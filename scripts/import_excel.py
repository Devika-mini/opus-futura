import pandas as pd
from datetime import datetime

from sqlmodel import Session, SQLModel

from app.core.database import engine
from app.models.concert import Concert


# -----------------------------
# 1. Create tables if not exist
# -----------------------------
SQLModel.metadata.create_all(engine)


# -----------------------------
# 2. Load Excel file
# -----------------------------
FILE_PATH = "data/season_concerts_export.xlsx"

df = pd.read_excel(FILE_PATH, header=1)

print("RAW COLUMNS:", df.columns.tolist())

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

print("NORMALIZED COLUMNS:", df.columns.tolist())
print("Original rows:", len(df))

# -----------------------------
# 3. Rename columns to clean names
# -----------------------------
df = df.rename(columns={
    "id_ev_booking": "booking_id",
    "date_start": "date_start",
    "title": "title",
    "subtitle": "subtitle",
    "room": "room",
    "tag1_e": "tag1",
    "tag2_e": "tag2",
    "genre": "genre",
    "cast_full": "cast_full",
    "program_full": "program_full"
})


# -----------------------------
# 4. Basic cleaning
# -----------------------------

# remove leading/trailing spaces in text columns
for col in df.columns:
    if df[col].dtype == "object":
        df.loc[:, col] = df[col].astype(str).str.strip()

# convert date column
df.loc[:, "date_start"] = pd.to_datetime(df["date_start"], errors="coerce")

# remove invalid rows
df = df.dropna(subset=["booking_id", "date_start", "title"])

# remove duplicates
df = df.drop_duplicates(subset=["booking_id"])

print("Clean rows:", len(df))


# -----------------------------
# 5. Insert into database
# -----------------------------
with Session(engine) as session:
    for _, row in df.iterrows():

        concert = Concert(
            booking_id=row["booking_id"],
            date_start=row["date_start"],
            title=row["title"],
            subtitle=row.get("subtitle"),
            room=row.get("room"),
            tag1=row.get("tag1"),
            tag2=row.get("tag2"),
            genre=row.get("genre"),
            cast_full=row.get("cast_full"),
            program_full=row.get("program_full"),
        )

        session.add(concert)

    session.commit()

print("Import completed successfully!")