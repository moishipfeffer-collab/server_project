from fastapi import FastAPI,HTTPException
from pydantic import BaseModel

app = FastAPI()

tickets = []

class Ticket(BaseModel):
    id:int = len(tickets)+1
    customer_name:str
    title:str
    description:str
    priority:str
    status:str = "OPEN"

@app.post("/tickets",status_code=201)
def add_ticket(ticket:Ticket):
    if len(ticket.customer_name) == 0:
        raise HTTPException(status_code=422,detail="name can not be empty")
    if len(ticket.title) == 0:
        raise HTTPException(status_code=422,detail="title can not be empty")
    if len(ticket.description) < 5:
        raise HTTPException(status_code=422,detail="description must be minimum 5 chars")
    if ticket.priority.upper() not in ["HIGH","LOW","MEDIUM"]:
        raise HTTPException(status_code=422,detail="priority must be low, high or medium")
    new_ticket = ticket.model_dump()
    tickets.append(new_ticket)




