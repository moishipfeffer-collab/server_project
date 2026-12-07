def get_ticket_by_id(tickets:list,ticket_id:int):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket
    return None

def get_by_status_priority(tickets,search_by:str,priority:str = None,status:str = None):
    chosen_tickets = []
    for ticket in tickets:
        if search_by == "priority":
            condition = ticket["priority"] == priority
        elif search_by == "status":
            condition = ticket["status"] == status.upper()
        else:
            condition = ticket["status"] == status and ticket["priority"] == priority
        if condition:
            chosen_tickets.append(ticket)
    return chosen_tickets