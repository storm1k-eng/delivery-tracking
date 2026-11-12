from src.models.application import Application



class SearchService:


    def __init__(self, delivery_service):
        self.delivery_service = delivery_service


    def search(self, query):
        query = str(query or "").strip()
        if not query:
            raise ValueError("Введите номер заявки или имя получателя")


        applications = self.delivery_service.get_all()


        for application in applications:
            if application.id.casefold() == query.casefold():
                return [application]


        needle = query.casefold()
        return [
            application for application in applications
            if needle in application.recipient_name.casefold()
        ]