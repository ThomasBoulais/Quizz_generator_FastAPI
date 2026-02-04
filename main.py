from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
from json import loads
import base64

def encode_b64(text: str):
    return base64.b64encode(text.encode('ascii')).decode('ascii')

def decode_b64(text: str):
    return base64.b64decode(text.encode('ascii')).decode('ascii')

api = FastAPI(
    title="exam API",
    description="My submission for the API course powered by FastAPI.",
    version="1.0.1",
    # openapi_tags= [
    #     {
    #         'name': 'home',
    #         'description' : 'default functions'
    #     },
    #     {
    #         'name': 'items',
    #         'description' : 'functions that are used to deal with items'
    #     }
    # ]
    )

credentials_db = {
    "alice": "wonderland",      # YWxpY2U6d29uZGVybGFuZA==
    "bob": "builder",           # Ym9iOmJ1aWxkZXI=
    "clementine": "mandarine"   # Y2xlbWVudGluZTptYW5kYXJpbmU=
    }

class Quizz(BaseModel):
    test_type: Optional[str] = None
    categories: Optional[List[str]] = None
    number_of_questions: int

class Question(BaseModel):
    admin_username: str
    admin_password: str
    question: str
    subject: str
    correct: Optional[str]=None
    use: str
    responseA: str
    responseB: str
    responseC: str
    responseD: Optional[str]=None

@api.get('/')
@api.get('/verify')
def verify():
    '''verify if the API is working
    '''
    return {"message": "L'API est fonctionnelle."}

def check_credentials(credentials=Header(None)):
    '''Check if Base64 string put in header is in correct format and present in credential_db
    '''
    try:
        idpass = decode_b64(credentials)
        id, password = idpass.split(':')
    except:
        raise HTTPException(
            status_code=400,
            detail='Error with the Base64 passed in header. Check for spelling and verify decoded has `username:password` structure')
    if credentials_db.get(id) != password:
        raise HTTPException(
            status_code=403,
            detail='Credentials not found in database')

@api.post('/generate_quizz')
def generate_quizz(quizz: Quizz, credentials=Header(None)):
    '''Generate a quizz from information passed in body (test_type, categories & number_of_questions)
    ''' 

    check_credentials(credentials)
    
    df_quest = pd.read_csv('questions.csv')
    try:
        if quizz.test_type is not None:
            if quizz.test_type in list(df_quest['use'].unique()):
                df_quest = df_quest[df_quest['use'] == quizz.test_type]
            else:
                raise HTTPException(
                    status_code=404,
                    detail=f'`test_type` value not found, must be one of {list(df_quest['use'].unique())}.')
        
        if quizz.categories is not None :
            if set(quizz.categories).issubset(list(df_quest['subject'].unique())):
                df_quest = df_quest[df_quest['subject'].isin(quizz.categories)]
            else:
                raise HTTPException(
                    status_code=404,
                    detail=f'at least one of the `categories` are not found, must be in {list(df_quest['subject'].unique())}.')

        if quizz.number_of_questions not in (5,10,20):
            raise HTTPException(
                status_code=400,
                detail='`number_of_questions` can only be 5, 10 or 20.')

        results = df_quest.sample(n=quizz.number_of_questions).reset_index().to_json(orient='index')
        return loads(results)
    
    except IndexError:
        raise HTTPException(
            status_code=404,
            detail='Unknown Index')
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail = str(e))

@api.post('/create_question')
def create_question(question: Question):
    '''Add a question to the database if you have admin credentials
    ''' 
    if question.admin_username != "admin" or question.admin_password != "4dm1N":
        raise HTTPException(
            status_code=403,
            detail='Credentials not found in database'
        )

    if question.correct not in ['A', 'B', 'C', 'D', 'A,B', 'A,C', 'A,D', 'B,C', 'B,D', 'C,D', 'A,B,C', 'A,B,D', 'A,C,D', 'B,C,D', 'A,B,C,D']:
        raise HTTPException(
            status_code=401,
            detail='`correct` field in question can only be of format `A` or `A,B` ... `A,B,C,D`.'
        )
    
    df_quest = pd.read_csv('questions.csv')
    new_question = pd.DataFrame({
        'question': [question.question],
        'subject': [question.subject],
        'correct': [question.correct],
        'use': [question.use],
        'responseA': [question.responseA],
        'responseB': [question.responseB],
        'responseC': [question.responseC],
        'responseD': [question.responseD]
    })
    df_quest = pd.concat([df_quest, new_question], ignore_index=True)
    df_quest.to_csv('questions.csv', index=False)
    return {'message': 'Question créée avec succès.'}