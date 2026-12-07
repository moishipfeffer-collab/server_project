from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field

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
        priority_tickets = []
        for ticket in tickets:
            if ticket["priority"] == priority:
                priority_tickets.append(ticket)
        return priority_tickets
    if status and not priority:
        status_tickets = []
        for ticket in tickets:
            if ticket["status"] == status:
                status_tickets.append(ticket)
        return priority_tickets
    chosen_tickets = []
    for ticket in tickets:
        if ticket["status"] == status or ticket["priority"] == priority:
            chosen_tickets.append(ticket)
    return chosen_tickets

@app.get("/tickets/summary")
def get_tickets_summary():
    total = len(tickets)
    open = 0
    in_progress = 0
    closed = 0
    high_priority_active = 0
    for ticket in tickets:
        if ticket["status"] == "OPEN":
            open += 1
        if ticket["status"] == "IN_PROGRESS":
            in_progress += 1 
        if ticket["status"] == "CLOSED":
            closed += 1
        if ticket["priority"] == "HIGH" and ticket["status"] != "CLOSED":
            high_priority_active += 1
    return {
"total": total,
"open": open,
"in_progress": in_progress,
"closed": closed,
"high_priority_active": high_priority_active
}

@app.get("/tickets/{ticket_id}")
def get_ticket_by_id(ticket_id:int):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket
    raise HTTPException(status_code=404,detail="Ticket not found")

@app.patch("/tickets/{ticket_id}/status")
def update_status(ticket_id:int,status:Status):
    if status.status.upper() not in ["OPEN","IN_PROGRESS","CLOSED"]:
        raise HTTPException(status_code=422,detail="not aloud status")
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            if ticket["status"] == "CLOSED" or ticket["status"] == status.status.upper():
                raise HTTPException(status_code=409,detail="Status change prohibited")
            ticket.update({"status":status.status.upper().strip()})
            return {"message":"ticket updated succesffully"}
    raise HTTPException(status_code=404,detail="ticket not found")

@app.delete("/tickets/{ticket_id}",status_code=204)
def delete_ricket(ticket_id:int):
    found = False
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            if ticket["status"] != "CLOSED":
                raise HTTPException(status_code=409,detail="the ticket is not closed yet!")
            tickets.remove(ticket)
            found = True
            break
    if not found:
        raise HTTPException(status_code=404,detail="ticket not found")



        