from typing import Type

from injector import Injector


def build_local_query_handler(injector: Injector, query_type: Type,
                              service_type: Type):
    def query_handler(query: query_type):
        service = injector.get(service_type)
        return service.execute(query)

    return {'effect_type': query_type, 'callback': query_handler}
