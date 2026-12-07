from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field
from helpres import get_by_status_priority,get_ticket_by_id

app = FastAPI()

tickets = []

class Ticket(BaseModel):
    customer_name:str
    title:str
    description:str
    priority:str
    status:str =Field(default="OPEN")

class Status(BaseModel):
    status:str

@app.post("/tickets",status_code=201)
def add_ticket(ticket:Ticket):
    if len(ticket.customer_name.strip()) == 0:
        raise HTTPException(status_code=422,detail="name can not be empty")
    if len(ticket.title.strip()) == 0:
        raise HTTPException(status_code=422,detail="title can not be empty")
    if len(ticket.description.strip()) < 5:
        raise HTTPException(status_code=422,detail="description must be minimum 5 chars")
    if ticket.priority.upper().strip() not in ["HIGH","LOW","MEDIUM"]:
        raise HTTPException(status_code=422,detail="priority must be low, high or medium")
    new_ticket = ticket.model_dump()
    new_ticket["id"] = tickets[-1]["id"]+1 if tickets else 1
    tickets.append(new_ticket)
    return {"message":"ticket added succesffully"}



@app.get("/tickets")
def get_tickets(priority:str | None = None,status:str | None = None):
    if not tickets:
        return tickets
    if not priority and not status:
        return tickets
    if priority and not status:
        return get_by_status_priority(tickets,"priority",priority=priority)
    elif status and not priority:
        return get_by_status_priority(tickets,"status",status=status)
    else:
        return get_by_status_priority(tickets,"status and priority",priority,status)

@app.get("/tickets/summary")
def get_tickets_summary():
    total = len(tickets)
    open = len([ticket for ticket in tickets if ticket["status"] == "OPEN"])
    in_progress = len([ticket for ticket in tickets if ticket["status"] == "IN_PROGRESS"])
    closed = len([ticket for ticket in tickets if ticket["status"] == "CLOSED"])
    high_priority_active = len([ticket for ticket in tickets if ticket["status"] != "CLOSED" and ticket["priority"].upper() == "HIGH"])
    return {
"total": total,
"open": open,
"in_progress": in_progress,
"closed": closed,
"high_priority_active": high_priority_active
}

@app.middleware("http")
async def request_info(request:Request,call_next):
    response = await call_next(request)
    print(f"{request.method} {request.url.path} -> {response.status_code}")
    return response

@app.get("/tickets/{ticket_id}")
def get_by_id(ticket_id:int):
    ticket = get_ticket_by_id(tickets,ticket_id)
    if ticket:
        return ticket
    raise HTTPException(status_code=404,detail="Ticket not found")

@app.patch("/tickets/{ticket_id}/status")
def update_status(ticket_id:int,status:Status):
    if status.status.upper() not in ["OPEN","IN_PROGRESS","CLOSED"]:
        raise HTTPException(status_code=422,detail="not aloud status")
    ticket = get_ticket_by_id(tickets,ticket_id)
    if not ticket:
        raise HTTPException(status_code=404,detail="ticket not found")    
    if ticket["status"] == "CLOSED" or ticket["status"] == status.status.upper():
        raise HTTPException(status_code=409,detail="Status change prohibited")
    ticket.update({"status":status.status.upper().strip()})
    return {"message":"ticket updated succesffully"}

@app.delete("/tickets/{ticket_id}",status_code=204)
def delete_ricket(ticket_id:int):
    ticket = get_ticket_by_id(tickets,ticket_id)
    if not ticket:
        raise HTTPException(status_code=404,detail="ticket not found")
    if ticket["status"] != "CLOSED":
        raise HTTPException(status_code=409,detail="the ticket is not closed yet!")
    tickets.remove(ticket)



        