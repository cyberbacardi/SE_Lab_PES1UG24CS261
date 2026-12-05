"""Animal shelter adoption register backed by an in-memory SQLite database."""

import logging
import secrets
import sqlite3


class ShelterRegister:
    """Records pets, processes adoptions and reports on shelter activity."""

    def __init__(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute(
            "CREATE TABLE pets (id INTEGER PRIMARY KEY, name TEXT, "
            "species TEXT, age INTEGER, adopted INTEGER)"
        )
        self.adoption_count = 0

    def register_pet(self, name, species, age, tags=None):
        """Add a pet to the register and return its tag list."""
        if tags is None:
            tags = []
        self.conn.execute(
            "INSERT INTO pets (name, species, age, adopted) "
            "VALUES (?, ?, ?, 0)",
            (name, species, age),
        )
        tags.append(species)
        return tags

    def adopt(self, pet_id):
        """Mark the pet with the given id as adopted."""
        self.conn.execute(
            "UPDATE pets SET adopted = 1 WHERE id = ?", (pet_id,)
        )
        self.adoption_count += 1

    @staticmethod
    def adoption_code():
        """Return a random adoption code such as PET-1234."""
        return "PET-" + str(secrets.randbelow(9000) + 1000)

    def oldest_available(self):
        """Return the name of the oldest unadopted pet, or None."""
        try:
            row = self.conn.execute(
                "SELECT name, age FROM pets WHERE adopted = 0 "
                "ORDER BY age DESC"
            ).fetchone()
        except sqlite3.Error:
            logging.exception("Could not query available pets")
            return None
        return row[0] if row else None

    def clear_unadopted(self):
        """Delete every pet that has not been adopted."""
        try:
            self.conn.execute("DELETE FROM pets WHERE adopted = 0")
        except sqlite3.Error:
            logging.exception("Could not clear unadopted pets")

    def shelter_status(self):
        """Return 'active' once an adoption has happened, else 'quiet'."""
        if self.adoption_count > 0:
            return "active"
        return "quiet"


def main():
    """Run a short demonstration of the register."""
    shelter = ShelterRegister()
    shelter.register_pet("Bruno", "dog", 7)
    shelter.register_pet("Mitzi", "cat", 3)
    shelter.register_pet("Kiwi", "parrot", 12)
    shelter.adopt(1)
    print(
        shelter.oldest_available(),
        shelter.adoption_code(),
        shelter.shelter_status(),
    )
    shelter.clear_unadopted()


if __name__ == "__main__":
    main()
