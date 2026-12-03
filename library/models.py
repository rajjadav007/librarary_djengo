import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

#Mongodb connection
client = MongoClient(
    os.getenv('MONGO_URL'),
    serverSelectionTimeoutMS=5000
)

db = client[os.getenv('MONGO_DB_NAME','library_db')]

collection = db['books']

class Book:
    #adding books
    @staticmethod
    def create(data):
        collection.insert_one(data)

    # get all books
    @staticmethod
    def get_all(username):
        books = list(collection.find({'created_by': username}).sort('_id',-1))
        for i in books:
            i['id'] = str(i.pop('_id'))
        return books

    #getting one book
    @staticmethod
    def get_by_id(book_id,username):
        if not ObjectId.is_valid(book_id):
            return None
        book = collection.find_one({'_id' : ObjectId(book_id),'created_by': username})
        if book:
            book['id'] = str(book.pop('_id'))
        return book
     #updating the book
    @staticmethod
    def update(book_id, username,data):
        if not ObjectId.is_valid(book_id):
            return 
        collection.update_one({'_id' : ObjectId(book_id),'created_by': username}, {'$set': data})

    # deleting the boo
    @staticmethod
    def delete(book_id, username):
        if not ObjectId.is_valid(book_id):
            return 
        collection.delete_one({'_id' : ObjectId(book_id),'created_by': username})   

    
        