
# Imports!
import PyPDF2 as pdf2
import regex as re
from datetime import datetime
from ..classes import Order

# PDFHandler
class PDFHandler:
    """Responsible for handling PDF's.
    """

    # private data members
    __pdf_name: str = None                                      # Name of the PDF
    reader = None                                         # Instance to handle pdf
    _orders_types_lists = ['web', 'ebay', 'payslips']           # A list containing all types of order names

    # constructor
    def __init__(self, filename: str):

        # Validations!
        assert type(filename) == str, "filename needs to be string"
        assert filename != "", "filename cannot be none"
        
        # initializing
        self.__pdf_name = filename
    
    # open
    def open(self):
        """Opens a PDF file.
        """
        with open(self.__pdf_name, 'rb') as file:
            self.reader = pdf2.PdfReader(self.__pdf_name, strict=False)

        # return self.reader
    
    # fetch_order_details
    def fetch_order_details(self, o_type: str) -> list:
        """Reads the PDF and fetch the details as specidifed by the order type.

        Args:
            o_type (str): Type of the order.
            It can be either ["web", "ebay", "payslips"]

        Returns:
            list: A list containing order details as per specified.
        """
        order_details = []
        from os import getlogin
        logged_in_user = getlogin()

        # validating o_type
        assert o_type != "", "o_type cannot be none"
        assert o_type in self._orders_types_lists
        _data = None
        _customer_name = None
        _total_items = None
        _price = None
        for page in self.reader.pages:
            content = page.extract_text()
            if o_type == 'web':
                # using regex to extract order number patter
                # searching for order ID
                data = re.search(string=content, pattern='Order[ ]Number..+[0-9]')
                if data:
                    _data = data
                # searching for customer name
                customer_name = re.search(string=content, pattern='INVOICE\n+[a-z,A-Z].+[a-z,A-Z]\n')
                if customer_name:
                    _customer_name = customer_name
                # searching for number of items
                total_items = re.search(string=content, pattern='Price\n+[0-9]....+[0-9]')
                if total_items:
                    _total_items = total_items
                # searching for price
                price = re.search(string=content, pattern='Total..+[0-9]')
                if price:
                    _price = price

                if _data and _customer_name and _total_items and _price:
                    date = datetime.now().date().strftime("%d-%m-%Y")
                    time = datetime.now().time().strftime("%I:%M %p")
                    _customer_name = _customer_name.group(0)
                    _customer_name = _customer_name.split('\n')[1]
                    _total_items = _total_items.group(0).split('\n')[1].split(' ')[2]
                    _price = _price.group(0).split(' ')[1]
                    order_id = _data.group(0).split(': ')[1]

                    order_details.append(Order(order_id, _customer_name, _total_items, _price, 'Processed', date, time))
                    _data = None
                    _customer_name = None
                    _total_items = None
                    _price = None
            elif o_type == 'ebay':
                raise NotImplemented
            elif o_type == 'payslips':
                raise NotImplemented
        
        return order_details
            
