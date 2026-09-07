from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """
    Standard pagination class for the API.
    Sets page size to 20 items per page.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100