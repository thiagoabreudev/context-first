"""
Database Configuration

MongoDB connection setup using Motor (async MongoDB driver).
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class DatabaseConfig:
    """MongoDB database configuration and connection management"""

    _client: Optional[AsyncIOMotorClient] = None
    _database: Optional[AsyncIOMotorDatabase] = None

    @classmethod
    async def connect(cls) -> None:
        """
        Connect to MongoDB.

        Reads connection string from MONGODB_URI environment variable.
        """
        mongodb_uri = os.getenv(
            "MONGODB_URI", "mongodb://localhost:27017"
        )
        db_name = os.getenv("MONGODB_DB_NAME", "context_first_dev")

        cls._client = AsyncIOMotorClient(mongodb_uri)
        cls._database = cls._client[db_name]

        # Test connection
        await cls._client.admin.command("ping")
        print(f"✅ Connected to MongoDB: {db_name}")

    @classmethod
    async def disconnect(cls) -> None:
        """Disconnect from MongoDB"""
        if cls._client:
            cls._client.close()
            print("❌ Disconnected from MongoDB")

    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        """
        Get MongoDB database instance.

        Returns:
            AsyncIOMotorDatabase instance

        Raises:
            RuntimeError: If database is not connected
        """
        if cls._database is None:
            raise RuntimeError(
                "Database not connected. Call DatabaseConfig.connect() first."
            )
        return cls._database


# Convenience function for dependency injection
def get_database() -> AsyncIOMotorDatabase:
    """Get MongoDB database for dependency injection"""
    return DatabaseConfig.get_database()
