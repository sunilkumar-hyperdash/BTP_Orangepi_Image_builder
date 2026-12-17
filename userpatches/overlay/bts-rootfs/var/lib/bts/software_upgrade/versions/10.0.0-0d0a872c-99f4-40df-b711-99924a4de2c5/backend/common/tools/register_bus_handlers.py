from injector import Injector

from apps.api.app.tools import register_command_handlers, register_query_handlers, register_event_handlers
from apps.api.event_handlers import api_event_handlers
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.query_bus.domain.query_bus import QueryBus
from domain.command_handlers import command_handlers
from domain.event_handlers import event_handlers
from domain.query_handlers import query_handlers
from domain.register_handlers import register_by_params


def register_domain_bus_handlers(injector: Injector):
    register_command_handlers(injector, injector.get(CommandBus), injector.get(EventBus), modules=[command_handlers])
    register_query_handlers(injector, injector.get(QueryBus), modules=[query_handlers])
    register_by_params(injector, injector.get(CommandBus), injector.get(EventBus))
    register_event_handlers(injector, injector.get(EventBus), modules=[event_handlers])


def register_api_bus_handlers(injector: Injector):
    register_event_handlers(injector, injector.get(EventBus), modules=[api_event_handlers])
