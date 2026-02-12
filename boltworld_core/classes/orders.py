

# This file contains the Order class

class Order:

    # private data members
    id: str                         # ID of the order
    customer: str                   # Name of the order customer
    total_items: str                # Total items in the order
    price: str                      # Price of the order
    status: str                     # Status of the order
    date: str                       # Date at which the order was added
    time: str                       # Time at which the order was processed by the handler
    duplicate: bool                 # True/False based on the order duplication


    # constructor
    def __init__(self, id, customer, total_items, price, status, date, time):
        self.id = id
        self.customer = customer
        self.total_items = total_items
        self.price = price
        self.status = status
        self.date = date
        self.time = time

    def to_list(self):
        return [self.id, self.customer, self.total_items, self.price, self.date, self.time]
    
    