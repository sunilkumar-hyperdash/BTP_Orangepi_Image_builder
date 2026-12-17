import csv
import json
import logging
import re
import sys
import threading
import time
import xml.etree.ElementTree as ET

from dataclasses import replace
from datetime import datetime
from math import ceil
from shutil import copyfile
from typing import List

from docopt import docopt
from injector import SingletonScope
from tqdm import tqdm

from adapter.input.cli import cli_config
from adapter.input.cli.csv_importer import create_techniques_dict_from_csv
from adapter.input.cli.cli_device import connect_to_device, wait_for_reading, wait_for
from adapter.input.cli.read.calibrator.calibration_handler import calibrate_all, calibrate, calibrate_fine, \
    calibrate_all_fine, dark_reading_calibration
from adapter.input.cli.read.read.reading_handler import light_reading, dark_reading, \
    perform_a_dark_reading, switch_led_on, switch_leds_off, read_photodiode_values
from adapter.input.cli.temperature.peltier.peltier_handler import set_peltier_fan_pwm, get_peltier_fan_speed
from adapter.internal.device.client import serial_commands, serial_responses
from adapter.internal.device.client.device_client import PumpDirections
from apps.api.app.api_type_hooks import ApiTypeHooksFetcher
from apps.api.config.photometer_config import PhotometerConfig
from apps.api.database import load_fixtures
from apps.cli.performance_testing.event_generation import generate_fake_events
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.db.schema_updater import SchemaUpdater
from common.get_injector import get_injector
from common.tools.register_bus_handlers import register_domain_bus_handlers
from domain.device.parameters.parameters_repository import DeviceParametersRepository
from domain.device.read.technique.absorbance.calculators.single_point_absorbance_calculator import \
    SinglePointAbsorbanceCalculator
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.reading.mono_dark_reading import MonoDarkReading

logger = logging.getLogger('CLI')


def cli_handler():
    """
    Usage:
        photometer.py calibrateAll [-d --device=<device_path>]
        photometer.py calibrateAllFine <target_counts> [-d --device=<device_path>]
        photometer.py calibrate <led_number> <start_led_intensity> <start_integration_time> [-d --device=<device_path>]
        photometer.py calibrateFine <led_number> <target_counts> [-d --device=<device_path>]
        photometer.py lightReading <led_number> <led_intensity> <integration_time> [-c -d --device=<device_path>
        --count=<number_of_measures> --delay=<time_between_measures>]
        photometer.py darkReading <integration_time> [-c -d --device=<device_path> --count=<number_of_measures> --delay=<time_between_measures>]
        photometer.py darkReadingCalibration [-c -d --device=<device_path>]
        photometer.py switchLedOn <led_number> <integration_time> [-d --device=<device_path>]
        photometer.py switchLedsOff [-d --device=<device_path>]
        photometer.py readPhotodiodeValues <integration_time> [-d --device=<device_path>]
        photometer.py ping <number_of_pings> [-d --device=<device_path>]
        photometer.py absorbanceMeasure <led_number> <led_intensity> <integration_time> [-c -d --device=<device_path> --count=<number_of_measures> --delay=<time_between_measures>]
        photometer.py sipAndAbsorbanceMeasure <sample_volume> <steps_by_10_ul> <steps_until_cuvette> <sipping_speed> <stabilization_time> <led_number> <led_intensity> <integration_time> [-c -d --device=<device_path>]
        photometer.py setSampleTemperature <celsius> [-d --device=<device_path>]
        photometer.py disableSampleTemperatureControl [-d --device=<device_path>]
        photometer.py enableSampleTemperatureControl [-d --device=<device_path>]
        photometer.py sip <steps> <speed> [-d --device=<device_path>]
        photometer.py spit <steps> <speed> [-d --device=<device_path>]
        photometer.py switchPumpOff [-d --device=<device_path>]
        photometer.py setDateTime <year> <month> <day> <day_of_week> <hour> <minutes> <daylight_saving> [-d --device=<device_path>]
        photometer.py getCurrentDateTime [-d --device=<device_path>]
        photometer.py dfu [-d --device=<device_path>]
        photometer.py halt [-d --device=<device_path>]
        photometer.py status [-d --device=<device_path>]
        photometer.py setCPUFanPwm <percentage> [-d --device=<device_path>]
        photometer.py setPeltierFanPwm <percentage> [-d --device=<device_path>]
        photometer.py getPeltierFanSpeed [-d --device=<device_path>]
        photometer.py setSysFanPwm <percentage> [-d --device=<device_path>]
        photometer.py beep [-d --device=<device_path>]
        photometer.py techniquesCSVToJSON <CSVFileName> [-d --device=<device_path>]
        photometer.py testResultsToCSV <testResultsFileName> [-d --device=<device_path>]
        photometer.py quickCheck [-d --device=<device_path>]
        photometer.py createDatabase <target>
        photometer.py migrateDatabase <from> <to>
        photometer.py flagPostActions <target>
        photometer.py generateFakeActivity <numberOfEvents> <target>
        photometer.py getFwVersion [-d --device=<device_path>]

    Options:
        -h --help           Show this screen
        -c --continuous     Repeat command until Control+C
        -d --debug          Debug mode
    """

    cli_config.waiting_for = ''
    cli_config.waiting_for_lock = threading.Event()
    cli_config.interesting_events = []
    cli_config.photodiode_1 = 0
    cli_config.photodiode_2 = 0
    cli_config.isDebugging = False

    arguments = docopt(str(cli_handler.__doc__), version='Photometer client 0.5')
    injector = get_injector()
    injector.binder.bind(PhotometerConfig, PhotometerConfig.get_config(), scope=SingletonScope)
    register_domain_bus_handlers(injector)

    if arguments['--debug']:
        logging.basicConfig(level=logging.DEBUG)
        cli_config.isDebugging = True
    else:
        logging.basicConfig(level=logging.INFO)

    logger.info('Starting')

    if arguments['calibrateAll']:
        calibrate_all(arguments)

    if arguments['calibrateAllFine']:
        calibrate_all_fine(arguments)

    elif arguments['calibrate']:
        calibrate(arguments)

    elif arguments['calibrateFine']:
        calibrate_fine(arguments)

    elif arguments['lightReading']:
        light_reading(arguments)

    elif arguments['darkReading']:
        dark_reading(arguments)

    elif arguments['darkReadingCalibration']:
        dark_reading_calibration(arguments)

    elif arguments['switchLedOn']:
        switch_led_on(arguments)

    elif arguments['switchLedsOff']:
        switch_leds_off(arguments)

    elif arguments['readPhotodiodeValues']:
        read_photodiode_values(arguments)

    elif arguments[serial_commands.PING]:
        device_client = connect_to_device(arguments)
        device_client.ping(sys.argv[2])
        time.sleep(1)
    elif arguments['absorbanceMeasure']:
        device_client = connect_to_device(arguments)
        integration_time = int(arguments['<integration_time>'])
        led_intensity = int(arguments['<led_intensity>'])
        led_number = int(arguments['<led_number>'])
        if arguments['--delay'] is not None:
            time_between_measures = int(arguments['--delay'])
        else:
            time_between_measures = 1
        number_of_measures = 1
        if arguments['--count'] is not None:
            number_of_measures = int(arguments['--count'])

        print('Performing a dark reading')
        device_client.new_reading(integration_time)
        reading = wait_for_reading(integration_time=integration_time, led_intensity=0, led_number=-1)
        a_dark_reading = MonoDarkReading(reading.photodiode_1, reading.photodiode_2,
                                         reading.parameters.integration_time)
        input('Place BASELINE and press ENTER.')
        device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                    led_number=led_number)
        baseline_reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                            led_number=led_number)
        input('Place SAMPLE and press ENTER.')
        print('led_number: led_intensity: integration_time: photodiode_1: photodiode_2: ratio: abs')
        while True:
            device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                        led_number=led_number)
            sample_reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                              led_number=led_number)
            calculate_and_show_absorbance(baseline_reading, a_dark_reading, integration_time, led_intensity, led_number,
                                          sample_reading)
            if '--count' in arguments:
                number_of_measures -= 1
            if number_of_measures == 0 and not arguments['--continuous']:
                break
            time.sleep(time_between_measures)
    elif arguments['sipAndAbsorbanceMeasure']:
        device_client = connect_to_device(arguments)
        sample_volume = int(arguments['<sample_volume>'])
        steps_by_10_ul = float(arguments['<steps_by_10_ul>'])
        steps_until_cuvette = int(arguments['<steps_until_cuvette>'])
        sipping_speed = int(arguments['<sipping_speed>'])
        stabilization_time = int(arguments['<stabilization_time>'])
        integration_time = int(arguments['<integration_time>'])
        led_intensity = int(arguments['<led_intensity>'])
        led_number = int(arguments['<led_number>'])
        print('Performing a dark reading')
        device_client.new_reading(integration_time)
        a_dark_reading = wait_for_reading(integration_time=integration_time, led_intensity=0,
                                        led_number=-1)
        place_a_sum(device_client, 'BASELINE', sample_volume, sipping_speed, steps_by_10_ul, steps_until_cuvette,
                    stabilization_time)
        device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                    led_number=led_number)
        baseline_reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                            led_number=led_number)
        place_a_sum(device_client, 'SAMPLE', sample_volume, sipping_speed, steps_by_10_ul, steps_until_cuvette,
                    stabilization_time)
        print('led_number: led_intensity: integration_time: photodiode_1: photodiode_2: ratio: abs')
        while True:
            device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                        led_number=led_number)
            sample_reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                              led_number=led_number)
            calculate_and_show_absorbance(baseline_reading, a_dark_reading, integration_time, led_intensity, led_number,
                                          sample_reading)
            if not arguments['--continuous']:
                break
            time.sleep(1)
    elif arguments['setSampleTemperature']:
        device_client = connect_to_device(arguments)
        desired_temperature = Temperature(round(float(arguments['<celsius>'])))
        device_client.set_sample_temperature(desired_temperature)
        wait_for('temperature_reached', ['temperature_changed'])
    elif arguments['disableSampleTemperatureControl']:
        device_client = connect_to_device(arguments)
        device_client.disable_sample_temperature_control()
        wait_for(serial_responses.ANSWER)
    elif arguments['enableSampleTemperatureControl']:
        device_client = connect_to_device(arguments)
        device_client.enable_sample_temperature_control()
        wait_for(serial_responses.ANSWER)
    elif arguments['sip']:
        device_client = connect_to_device(arguments)
        steps = int(arguments['<steps>'])
        speed = int(arguments['<speed>'])
        device_client.switch_pump_on(steps=steps, speed=speed, direction=PumpDirections.SIP)
        wait_for('switch_pump_on_done', ['pump_progress'])
    elif arguments['spit']:
        device_client = connect_to_device(arguments)
        steps = int(arguments['<steps>'])
        speed = int(arguments['<speed>'])
        device_client.switch_pump_on(steps=steps, speed=speed, direction=PumpDirections.SPIT)
        wait_for('switch_pump_on_done', ['pump_progress'])
    elif arguments['switchPumpOff']:
        device_client = connect_to_device(arguments)
        device_client.switch_pump_off()
        wait_for(serial_responses.ANSWER)
    elif arguments['getCurrentDateTime']:
        device_client = connect_to_device(arguments)
        device_client.get_current_date_time()
        wait_for(serial_responses.CURRENT_DATETIME_FETCHED)
    elif arguments['setDateTime']:
        device_client = connect_to_device(arguments)
        year = int(arguments['<year>'])
        month = int(arguments['<month>'])
        day = int(arguments['<day>'])
        day_of_week = int(arguments['<day_of_week>'])
        hour = int(arguments['<hour>'])
        minutes = int(arguments['<minutes>'])
        daylight_saving = arguments['<daylight_saving>']
        device_client.set_datetime(year=year, month=month, day=day, day_of_week=day_of_week, hour=hour, minutes=minutes,
                                   daylight_saving=daylight_saving)
        wait_for(serial_responses.ANSWER)
    elif arguments['dfu']:
        device_client = connect_to_device(arguments)
        device_client.go_to_dfu_mode()
        wait_for(serial_responses.ANSWER)
    elif arguments['halt']:
        device_client = connect_to_device(arguments)
        device_client.halt()
        wait_for(serial_responses.ANSWER)
    elif arguments['status']:
        device_client = connect_to_device(arguments)
        device_client.device_status()
        wait_for(serial_commands.DEVICE_STATUS)
    elif arguments['setCPUFanPwm']:
        device_client = connect_to_device(arguments)
        device_client.set_cpu_fan_pwm(int(arguments['<percentage>']))
        wait_for(serial_responses.ANSWER)
    elif arguments['setPeltierFanPwm']:
        set_peltier_fan_pwm(arguments)
    elif arguments['getPeltierFanSpeed']:
        get_peltier_fan_speed(arguments)
    elif arguments['setSysFanPwm']:
        device_client = connect_to_device(arguments)
        device_client.set_sys_fan_pwm(int(arguments['<percentage>']))
        wait_for(serial_responses.ANSWER)
    elif arguments[serial_commands.BEEP]:
        device_client = connect_to_device(arguments)
        device_client.beep()
        wait_for(serial_responses.ANSWER)
    elif arguments['techniquesCSVToJSON']:
        input_file = arguments['<CSVFileName>']
        result = create_techniques_dict_from_csv(injector.get(ApiTypeHooksFetcher)(), input_file)
        print(json.dumps(result, indent=2, sort_keys=True))
    elif arguments['testResultsToCSV']:
        tree = ET.parse(arguments['<testResultsFileName>'])
        root = tree.getroot()
        test_results = [{
            'location': '.'.join(map(str, test.attrib['locationUrl'].split("://")[1].split(".")[:-1])),
            'name': re.sub(r"_", ' ', test.attrib['name']),
            'status': test.attrib['status']
        } for test in root.iterfind(".//test")]
        test_results[0].keys()
        writer = csv.DictWriter(sys.stdout, fieldnames=test_results[0].keys())
        writer.writeheader()
        [writer.writerow(row) for row in test_results]
    elif arguments['quickCheck']:
        device_client = connect_to_device(arguments)
        for led in range(0, 8):
            print(f'Switching led {led} on')
            device_client.switch_led_on(led, 100)
            wait_for(serial_responses.ANSWER, include_waited_event=False)
            time.sleep(3)
            device_client.switch_leds_off()
            wait_for(serial_responses.ANSWER, include_waited_event=False)
        print('Testing pump...')
        device_client.switch_pump_on(200, 10, PumpDirections.SIP)
        wait_for('switch_pump_on_done', include_waited_event=False)
        input('COVER photodiodes and press a key to continue...')
        reading = perform_a_dark_reading(device_client, 10)
        print('dark:%d:%d:%d:%.2f' % (
            10, reading.photodiode_1, reading.photodiode_2, round(reading.photodiode_2 / reading.photodiode_1, 2)))
        input('UNCOVER photodiodes and press a key to continue...')
        reading = perform_a_dark_reading(device_client, 10)
        print('saturated:%d:%d:%d:%.2f' % (
            10, reading.photodiode_1, reading.photodiode_2, round(reading.photodiode_2 / reading.photodiode_1, 2)))
        print('heating to 38')
        start = time.time()
        desired_temperature = Temperature(round(float(37)))
        device_client.set_sample_temperature(desired_temperature)
        wait_for('temperature_reached', include_waited_event=False)
        end = time.time()
        print(f'Heating took {time.strftime("%H:%M:%S", time.gmtime(end - start))} s')
        print("Done!")
    elif arguments['createDatabase']:
        from common.cqrs.sequential_bus.sequential_bus import SequentialBus
        target_path = arguments['<target>']
        __use_target_path_as_database_url_config(injector, target_path)
        print(f"Creating database in {target_path}...")
        schema_updater = SchemaUpdater(target_path, rows_to_check=100)
        schema_updater.update_schema()
        print(f"Database created. You can now point your app to {target_path}")
        load_fixtures(injector)
        injector.get(SequentialBus).drain()
        print("Fixtures loaded.")
    elif arguments['migrateDatabase']:
        from_path = arguments['<from>']
        to_path = arguments['<to>']
        print(f"Migrating database from {from_path} to {to_path}...")
        copyfile(src=from_path, dst=to_path)
        schema_updater = SchemaUpdater(to_path, rows_to_check=100)
        schema_updater.update_schema()
        print(f"Database migrated. You can now point your app to {to_path}")
    elif arguments["flagPostActions"]:
        target_path = arguments["<target>"]
        __use_target_path_as_database_url_config(injector, target_path)
        print(f"Flagging post actions in {target_path}...")
        device_parameters_repository: DeviceParametersRepository = injector.get(DeviceParametersRepository)
        device_parameters = device_parameters_repository.get()
        device_parameters_repository.save(replace(device_parameters, software_upgrade_post_actions_pending=True))
        print("Post actions flagged")
    elif arguments['generateFakeActivity']:
        target_path = arguments['<target>']
        __use_target_path_as_database_url_config(injector, target_path)
        number_of_events = int(arguments['<numberOfEvents>'])

        event_bus = injector.get(EventBus)
        technique_definitions_repository = injector.get(TechniqueDefinitionsRepository)

        available_technique_ids = list(map(lambda d: d.id, technique_definitions_repository.all()))
        fake_events = flatten([
            generate_fake_events(available_technique_ids, datetime.now())
            for _ in range(ceil(number_of_events / 4))
        ])[:number_of_events]

        for event in tqdm(fake_events, "Generating fake activity..."):
            event_bus.publish(event)
    elif arguments['getFwVersion']:
        device_client = connect_to_device(arguments)
        device_client.get_fw_version()
        wait_for(serial_responses.FW_VERSION_FETCHED)
    else:
        logging.error('Unknown command')


def __use_target_path_as_database_url_config(injector, target_path):
    config = injector.get(PhotometerConfig)
    config.repositories = "sql"
    config.database_url = target_path


def find_rec(node, element):
    for item in node.findall(element):
        yield item
        for child in find_rec(item, element):
            yield child


def calculate_and_show_absorbance(baseline_reading, dark_reading, integration_time, led_intensity, led_number,
                                  sample_reading):
    absorbance = SinglePointAbsorbanceCalculator().add_dark(dark_reading).add_baseline(baseline_reading).add_sample(
        sample_reading)
    print('%d:%d:%d:%d:%d:%.2f:%.4f' % (
        led_number, led_intensity, integration_time, sample_reading.photodiode_1, sample_reading.photodiode_2,
        round(sample_reading.photodiode_2 / sample_reading.photodiode_1, 2), absorbance.calculate().value))
    sys.stdout.flush()


def place_a_sum(device_client, sample_name, sample_volume, sipping_speed, steps_by_10_ul, steps_until_cuvette,
                stabilization_time):
    input(f'Place {sample_name.upper()} and press ENTER.')
    total_steps_to_sip = (sample_volume / 10) * steps_by_10_ul
    print(f'Sipping {total_steps_to_sip} steps at {sipping_speed}')
    device_client.switch_pump_on(total_steps_to_sip, sipping_speed, PumpDirections.SIP)
    wait_for('switch_pump_on_done', ['pump_progress'])
    input(f'Remove {sample_name.upper()} and press ENTER.')
    print(f'Placing {sample_name.lower()}...')
    device_client.switch_pump_on(steps_until_cuvette, sipping_speed, PumpDirections.SIP)
    wait_for('switch_pump_on_done', ['pump_progress'])
    print(f'Waiting {stabilization_time}s to let {sample_name} calm down...')
    time.sleep(stabilization_time)


def flatten(list: List) -> List:
    return [item for sublist in list for item in sublist]
