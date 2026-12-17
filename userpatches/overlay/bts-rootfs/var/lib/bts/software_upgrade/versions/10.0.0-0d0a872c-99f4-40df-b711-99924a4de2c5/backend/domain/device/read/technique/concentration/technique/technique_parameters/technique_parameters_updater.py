from dataclasses import replace
from typing import List, Union

from injector import inject
from polypie import polymorphic

from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_updated import \
    TechniqueDefinitionUpdated
from domain.device.read.technique.concentration.technique.technique_definition.types import CalibrationPointMeasure, \
    CalibrationTypes, \
    EnabledDisabledTypes, CalibrationPoint
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_created import \
    TechniqueParametersCreated
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_updated import \
    TechniqueParametersUpdated
from domain.math.functions import intersection


def set_calibration_point_measure(calibration_point_measure: CalibrationPointMeasure,
                                  standard_calibration: List[CalibrationPointMeasure]) -> List[CalibrationPointMeasure]:
    standard_calibration_points = list(
        filter(lambda point: point.number != calibration_point_measure.number, standard_calibration))
    standard_calibration_points.append(calibration_point_measure)
    standard_calibration_points.sort(key=lambda x: x.number)

    return standard_calibration_points


class TechniqueParametersUpdater:
    @inject
    def __init__(self,
                 repository: TechniqueParametersRepository,
                 technique_definition_repository: TechniqueDefinitionsRepository):
        self.technique_definition_repository = technique_definition_repository
        self.repository = repository

    @polymorphic
    def handle(self, event: Union[TechniqueDefinitionUpdated, TechniqueParametersCreated]):
        parameters = self.repository.search_by_id(event.technique_definition.id)
        if parameters is None:
            parameters = self.create_new_parameters(event)

        if event.technique_definition.calibration == CalibrationTypes.FACTOR:
            parameters = self.update_factor_parameters(event, parameters)
        elif event.technique_definition.calibration == CalibrationTypes.STANDARD \
                and self.needs_recalibration(event, parameters):
            parameters = self.reset_standard_parameters(event, parameters)

        if self.needs_to_reset_blank(event):
            parameters = self.reset_blank(parameters)

        self.repository.save(parameters)
        return [TechniqueParametersUpdated(parameters=parameters)]

    def reset_standard_parameters(self, event: TechniqueDefinitionUpdated, parameters: TechniqueParameters):
        return replace(parameters,
                       calibration_errors=[],
                       needs_calibration=True,
                       standard_calibration=[],
                       standard_factors=[],
                       standard_date=None)

    def update_factor_parameters(self, event: TechniqueDefinitionUpdated, parameters: TechniqueParameters):
        return replace(parameters,
                       calibration_errors=[],
                       factor=event.technique_definition.factor,
                       factor_date=event.updated_at,
                       needs_calibration=False)

    def create_new_parameters(self, event: TechniqueDefinitionUpdated):
        return TechniqueParameters(technique_id=event.technique_definition.id,
                                   factor=event.technique_definition.factor if event.technique_definition.calibration == CalibrationTypes.FACTOR else None,
                                   factor_date=event.updated_at if event.technique_definition.calibration == CalibrationTypes.FACTOR else None,
                                   needs_calibration=False if event.technique_definition.calibration == CalibrationTypes.FACTOR else True,
                                   )

    @polymorphic
    def handle(self, event: ConcentrationBlankMeasured):
        current_technique_parameters = self.repository.search_by_id(event.technique_id)
        if current_technique_parameters is None:
            current_technique_parameters = TechniqueParameters(technique_id=event.technique_id)

        self.repository.save(replace(current_technique_parameters,
                                     reagent_blank_absorbance=event.absorbance,
                                     reagent_blank_date=event.occurred_at))
        return [TechniqueParametersUpdated(parameters=current_technique_parameters)]

    @polymorphic
    def handle(self, event: ConcentrationCalibrationMeasured):
        current_technique_parameters = self.repository.search_by_id(event.technique_id)
        if current_technique_parameters is None:
            current_technique_parameters = TechniqueParameters(technique_id=event.technique_id)

        standard_calibration_points = event.standard_calibration_set
        factors = event.standard_factors

        needs_calibration = not event.completed

        new_parameters = replace(current_technique_parameters,
                                 standard_calibration=standard_calibration_points,
                                 needs_calibration=needs_calibration,
                                 standard_date=event.occurred_at,
                                 standard_factors=factors,
                                 calibration_errors=event.calibration_errors
                                 )
        self.repository.save(new_parameters)
        return [TechniqueParametersUpdated(parameters=new_parameters)]

    def enabled_points(self, standard_calibration_points: List[CalibrationPoint]):
        return list(
            filter(lambda x: x.enabled == EnabledDisabledTypes.ENABLED,
                   standard_calibration_points))

    def any_calibration_concentration_has_changed(self, definition: List[CalibrationPoint],
                                                  parameters: List[CalibrationPointMeasure]):
        return [
                   point
                   for i, point in enumerate(definition)
                   if parameters[i].concentration != point.concentration
               ].__len__() > 0

    def needs_calibration_invalidation_due_changed_points(self, definition: List[CalibrationPoint],
                                                          parameters: List[CalibrationPointMeasure]):
        if definition.__len__() == parameters.__len__():
            return self.any_calibration_concentration_has_changed(definition,
                                                                  parameters)
        else:
            return True

    def needs_recalibration(self, event: TechniqueDefinitionUpdated, parameters: TechniqueParameters):
        return self.needs_calibration_invalidation_due_changed_points(
            self.enabled_points(event.technique_definition.standard_calibration_points),
            parameters.standard_calibration) \
               or self.needs_calibration_due_property_changes(event.changed_properties)

    def needs_calibration_due_property_changes(self, property_changes: List[str]):
        properties_that_need_recalibration = ['temperature', 'sample_volume', 'measure_type', 'reaction_type',
                                              'reading_mode', 'reading_wavelength', 'reference_reading_wavelength',
                                              'incubation_time', 'reading_time', 'stabilization_time']
        return intersection(property_changes, properties_that_need_recalibration).__len__() > 0

    def needs_to_reset_blank(self, event: TechniqueDefinitionUpdated):
        return self.needs_calibration_due_property_changes(event.changed_properties)

    def reset_blank(self, parameters: TechniqueParameters):
        return replace(parameters, reagent_blank_date=None, reagent_blank_absorbance=None)
