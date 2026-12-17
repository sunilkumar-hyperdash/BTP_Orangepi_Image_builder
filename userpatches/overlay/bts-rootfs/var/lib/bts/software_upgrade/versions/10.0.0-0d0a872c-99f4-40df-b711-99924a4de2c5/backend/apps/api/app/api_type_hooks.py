from typing import Dict, Type, TypeVar, Callable

from domain.application.context_error_reporting.contexts import ApplicationContext

from domain.cloud.send_report.send_report import SendReportTarget
from domain.device.cuvette_type import CuvetteType
from domain.device.flow_cell_cuvette import FlowCellCuvette

T = TypeVar('T')
TypeHooks = Dict[Type[T], Callable[[Dict], T]]


# This is needed as injector is not able to provide a type that is a dict AFAIK
class ApiTypeHooksFetcher:
    def __init__(self):
        self.__hooks = None

    def __call__(self, *args, **kwargs) -> TypeHooks:
        if self.__hooks is None:
            self.__hooks = get_api_type_hooks()
        return self.__hooks


# DO NOT USE THIS DIRECTLY UNLESS IT'S FOR CLI PURPOSES
def get_api_type_hooks() -> TypeHooks:
    from common.time.period import TimePeriodType
    from domain.device.operations.operator_id import OperatorId
    from domain.device.read.procedure_id import ProcedureId
    from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
    from domain.device.read.technique.concentration.calibration.calibration_error import CalibrationError
    from domain.device.read.technique.concentration.calibration.factor import Factor
    from domain.device.read.technique.concentration.concentration import Concentration
    from domain.device.read.technique.concentration.sample.sample_id import SampleId
    from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, \
        EnabledDisabledTypes, CalibrationTypes, MeasureTypes, ReadingMode, ReactionTypes
    from domain.device.read.technique.sum_placing.reading_type import ReadingType
    from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
    from domain.device.settings.device_settings import DeviceSettings
    from domain.measure.absorbance.absorbance import Absorbance
    from dateutil.parser import parse
    from domain.measure.concentration.historical_data.export.export_options import HistoricalDataExportFormats
    from domain.operation_id import OperationId
    from domain.reading.reading_id import ReadingId
    from datetime import datetime
    from domain.cloud.send_report.case_id import CaseId
    return {
        Absorbance: lambda x: None if x == 'null' else Absorbance(x),
        ApplicationContext: lambda x: ApplicationContext(x),
        CalibrationError: lambda x: CalibrationError(x),
        CalibrationTypes: lambda x: CalibrationTypes(x),
        CaseId: lambda x: CaseId(x),
        Concentration: lambda x: Concentration(x),
        datetime: lambda x: parse(x, ignoretz=True),
        DeviceSettings: lambda x: DeviceSettings(x),
        EnabledDisabledTypes: lambda x: EnabledDisabledTypes(x),
        HistoricalDataExportFormats: lambda x: HistoricalDataExportFormats(x),
        Factor: lambda x: Factor(x),
        MeasureTypes: lambda x: MeasureTypes(x),
        OperatorId: lambda x: OperatorId(x),
        OperationId: lambda x: OperationId(x),
        ProcedureId: lambda x: ProcedureId(x),
        ReactionTypes: lambda x: ReactionTypes(x),
        ReadingId: lambda x: ReadingId(x),
        ReadingMode: lambda x: ReadingMode(x),
        ReadingType: lambda x: ReadingType(x),
        SampleId: lambda x: SampleId(x),
        SendReportTarget: lambda x: SendReportTarget(x),
        TechniqueId: lambda x: TechniqueId(x),
        Temperature: lambda x: Temperature(x),
        TimePeriodType: lambda x: TimePeriodType(x),
        Issue: lambda x: Issue(x),
        int: lambda x: None if x == 'null' else int(x),
        float: lambda x: None if x == 'null' else float(x),
        FlowCellCuvette: lambda x: FlowCellCuvette(x),
        CuvetteType: lambda x: CuvetteType(x),
    }
