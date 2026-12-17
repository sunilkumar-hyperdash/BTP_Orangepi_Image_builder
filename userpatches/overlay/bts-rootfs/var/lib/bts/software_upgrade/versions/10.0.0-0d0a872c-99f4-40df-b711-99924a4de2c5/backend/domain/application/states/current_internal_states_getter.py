from injector import inject

from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.application.states.current_internal_states_provider import CurrentInternalStatesProvider
from domain.application.states.get_current_internal_states import GetCurrentInternalStates


class CurrentInternalStatesGetter(QueryHandler):
    @inject
    def __init__(self, current_internal_states_provider: CurrentInternalStatesProvider):
        self.__current_internal_states_provider = current_internal_states_provider

    def execute(self, query: GetCurrentInternalStates) -> dict:
        return self.__current_internal_states_provider.get_current_internal_state()
