import os
from pymongo import MongoClient
from pymongo.errors import CollectionInvalid

# Use the MONGO_URI from environment variables (set in docker-compose)
uri = os.environ.get('MONGO_URI', 'mongodb://127.0.0.1:27017/kgames')
client = MongoClient(uri, serverSelectionTimeoutMS=5000)  # Added timeout for faster error detection

# Database and collections
db = None
users_collection = None
games_collection = None

# User schema validation
user_schema = {
    "validator": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["name", "discordId"],
            "properties": {
                "_id": {
                    "bsonType": "objectId",
                    "description": "Auto-generated MongoDB document ID"
                },
                "name": {
                    "bsonType": "string",
                    "description": "User's name - required"
                },
                "discordId": {
                    "bsonType": "string",
                    "description": "User's Discord ID - required"
                },
                "restrictions": {
                    "bsonType": "string",
                    "description": "User's restrictions - optional"
                }
            }
        }
    },
    "validationLevel": "strict"
}

# Game schema validation
game_schema = {
    "validator": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["name", "players", "playerList", "king", "turns"],
            "properties": {
                "_id": {
                    "bsonType": "objectId",
                    "description": "Auto-generated MongoDB document ID"
                },
                "name": {
                    "bsonType": "string",
                    "description": "Game name - required"
                },
                "players": {
                    "bsonType": "int",
                    "description": "Number of players - required"
                },
                "playerList": {
                    "bsonType": "array",
                    "items": {
                        "bsonType": "string"
                    },
                    "description": "List of player Discord IDs - required"
                },
                "king": {
                    "bsonType": "string",
                    "description": "Discord ID of the king - required"
                },
                "turns": {
                    "bsonType": "array",
                    "items": {
                        "bsonType": "object",
                        "required": ["mission", "eliminatedUsers", "turnNumber", "accusations"],
                        "properties": {
                            "mission": {
                                "bsonType": "string",
                                "description": "Mission string set by the king - required"
                            },
                            "eliminatedUsers": {
                                "bsonType": "array",
                                "items": {
                                    "bsonType": "string"
                                },
                                "description": "Array of eliminated user Discord IDs"
                            },
                            "turnNumber": {
                                "bsonType": "int",
                                "description": "Turn number"
                            },
                            "accusations": {
                                "bsonType": "array",
                                "items": {
                                    "bsonType": "object",
                                    "required": ["userId", "accusation", "result"],
                                    "properties": {
                                        "userId": {
                                            "bsonType": "string",
                                            "description": "User Discord ID"
                                        },
                                        "accusation": {
                                            "bsonType": "string",
                                            "description": "Accusation string"
                                        },
                                        "result": {
                                            "bsonType": "bool",
                                            "description": "Result of accusation"
                                        }
                                    }
                                },
                                "description": "Array of accusations"
                            }
                        }
                    },
                    "description": "Array of turn objects"
                }
            }
        }
    },
    "validationLevel": "strict"
}


def connect():
    """Connect to MongoDB"""
    global db, users_collection, games_collection
    
    try:
        # Test the connection before proceeding
        client.admin.command('ping')
        
        # Connect to database
        db = client.kgames
        
        # Set up collections with schemas
        try:
            db.create_collection('users', **user_schema)
        except CollectionInvalid as e:
            if 'already exists' in str(e):
                # Collection exists, update the validation schema
                db.command({
                    "collMod": "users",
                    "validator": user_schema["validator"]
                })
            else:
                print(f"Error creating users collection: {e}")
        
        users_collection = db.users
        games_collection = db.games
        
        print(f"Connected to MongoDB at {uri}")
        return db
    except Exception as error:
        print(f"Failed to connect to MongoDB: {error}")
        raise error

def close():
    """Close MongoDB connection"""
    client.close()
    print("MongoDB connection closed")

# User operations
class Users:
    @staticmethod
    def find_one(filter_dict):
        return users_collection.find_one(filter_dict)
    
    @staticmethod
    def find(filter_dict):
        return list(users_collection.find(filter_dict))
    
    @staticmethod
    def insert_one(document):
        return users_collection.insert_one(document)
    
    @staticmethod
    def update_one(filter_dict, update_dict):
        return users_collection.update_one(filter_dict, {"$set": update_dict})
    
    @staticmethod
    def delete_one(filter_dict):
        return users_collection.delete_one(filter_dict)

# Games operations
class Games:
    @staticmethod
    def find_one(filter_dict):
        return games_collection.find_one(filter_dict)
    
    @staticmethod
    def find(filter_dict):
        return list(games_collection.find(filter_dict))
    
    @staticmethod
    def insert_one(document):
        return games_collection.insert_one(document)
    
    @staticmethod
    def update_one(filter_dict, update_dict):
        return games_collection.update_one(filter_dict, {"$set": update_dict})
    
    @staticmethod
    def delete_one(filter_dict):
        return games_collection.delete_one(filter_dict)

# Create instances for export
users = Users()
games = Games()

def get_db():
    """Get the database instance"""
    return db
