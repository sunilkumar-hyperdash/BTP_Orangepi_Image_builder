from colorama import Fore
import json
from datetime import datetime
import numpy as np
from time import sleep
import os
import sys
import glob
import serial
import threading

ruta_ficheros = "/usr/local/bts/install/resultados_placas_bts"

placa = {"board_serial_number": "",
         "date": "",
         "time": "",
         "board_work_type": "",
         "firmware_version": "",
         "test_version": "1.2",
         "test_duration": "",
         "test_result": False,
         "start_temperature": 0,
         "time_37_25": "",
         "time_25_37": ""}

values = {"mp_0": 0,
          "rp_0": 0,
          "mp_1": 0,
          "rp_1": 0,
          "mp_2": 0,
          "rp_2": 0,
          "mp_3": 0,
          "rp_3": 0,
          "mp_4": 0,
          "rp_4": 0,
          "mp_5": 0,
          "rp_5": 0,
          "mp_6": 0,
          "rp_6": 0,
          "mp_7": 0,
          "rp_7": 0,
          # "md1000": 0,
          # "rd1000": 0,
          # "md2000": 0,
          # "rd2000": 0,
          # "md5000": 0,
          # "rd5000": 0,
          # "md10000": 0,
          # "rd10000": 0,
          # "md20000": 0,
          # "rd20000": 0,
          # "md50000": 0,
          # "rd50000": 0,
          # "md100000": 0,
          # "rd100000": 0,
          # "md200000": 0,
          # "rd200000": 0,
          # "md500000": 0,
          # "rd500000": 0,
          "md_slope": 0,
          "md_intersection": 0,
          "rd_slope": 0,
          "rd_intersection": 0,
          # "standard_desviation_md1000": 0,
          # "standard_desviation_rd1000": 0,
          # "standard_desviation_md2000": 0,
          # "standard_desviation_rd2000": 0,
          # "standard_desviation_md5000": 0,
          # "standard_desviation_rd5000": 0,
          # "standard_desviation_md10000": 0,
          # "standard_desviation_rd10000": 0,
          # "standard_desviation_md20000": 0,
          # "standard_desviation_rd20000": 0,
          # "standard_desviation_md100000": 0,
          # "standard_desviation_rd100000": 0,
          "standard_desviation_md200000": 0,
          "standard_desviation_rd200000": 0,
          "standard_desviation_md500000": 0,
          "standard_desviation_rd500000": 0,
          "rpmventpelt": 0,
          "temp25": 0,
          "temp25_2": 0,
          "temp37": 0,
          "temp37_2": 0}

values_result = {"mp_0_result": False,
                 "rp_0_result": False,
                 "mp_1_result": False,
                 "rp_1_result": False,
                 "mp_2_result": False,
                 "rp_2_result": False,
                 "mp_3_result": False,
                 "rp_3_result": False,
                 "mp_4_result": False,
                 "rp_4_result": False,
                 "mp_5_result": False,
                 "rp_5_result": False,
                 "mp_6_result": False,
                 "rp_6_result": False,
                 "mp_7_result": False,
                 "rp_7_result": False,
                 # "md1000_result": False,
                 # "rd1000_result": False,
                 # "md2000_result": False,
                 # "rd2000_result": False,
                 # "md5000_result": False,
                 # "rd5000_result": False,
                 # "md10000_result": False,
                 # "rd10000_result": False,
                 # "md20000_result": False,
                 # "rd20000_result": False,
                 # "md50000_result": False,
                 # "rd50000_result": False,
                 # "md100000_result": False,
                 # "rd100000_result": False,
                 # "md200000_result": False,
                 # "rd200000_result": False,
                 # "md500000_result": False,
                 # "rd500000_result": False,
                 "md_slope_result": False,
                 "md_intersection_result": False,
                 "rd_slope_result": False,
                 "rd_intersection_result": False,
                 # "standard_desviation_md1000_result": False,
                 # "standard_desviation_rd1000_result": False,
                 # "standard_desviation_md2000_result": False,
                 # "standard_desviation_rd2000_result": False,
                 # "standard_desviation_md5000_result": False,
                 # "standard_desviation_rd5000_result": False,
                 # "standard_desviation_md10000_result": False,
                 # "standard_desviation_rd10000_result": False,
                 # "standard_desviation_md20000_result": False,
                 # "standard_desviation_rd20000_result": False,
                 # "standard_desviation_md50000_result": False,
                 # "standard_desviation_rd50000_result": False,
                 # "standard_desviation_md100000_result": False,
                 # "standard_desviation_rd100000_result": False,
                 "standard_desviation_md200000_result": False,
                 "standard_desviation_rd200000_result": False,
                 "standard_desviation_md500000_result": False,
                 "standard_desviation_rd500000_result": False,
                 "rpmventpelt_result": False,
                 "temp25_result": False,
                 "temp25_2_result": False,
                 "temp37_result": False,
                 "temp37_2_result": False}

ref_values = {"mp_0_ref_min": 300000, "mp_0_ref_max": 1000000,
              "mp_1_ref_min": 250000, "mp_1_ref_max": 800000,
              "mp_2_ref_min": 250000, "mp_2_ref_max": 900000,
              "mp_3_ref_min": 150000, "mp_3_ref_max": 750000,
              "mp_4_ref_min": 200000, "mp_4_ref_max": 800000,
              "mp_5_ref_min": 200000, "mp_5_ref_max": 900000,
              "mp_6_ref_min": 150000, "mp_6_ref_max": 950000,
              "mp_7_ref_min": 200000, "mp_7_ref_max": 1050000,
              "rp_0_ref_min": 40000, "rp_0_ref_max": 300000,
              "rp_1_ref_min": 40000, "rp_1_ref_max": 350000,
              "rp_2_ref_min": 40000, "rp_2_ref_max": 400000,
              "rp_3_ref_min": 40000, "rp_3_ref_max": 400000,
              "rp_4_ref_min": 40000, "rp_4_ref_max": 450000,
              "rp_5_ref_min": 40000, "rp_5_ref_max": 600000,
              "rp_6_ref_min": 40000, "rp_6_ref_max": 650000,
              "rp_7_ref_min": 40000, "rp_7_ref_max": 850000,
              "md1000_ref_min": 3300, "md1000_ref_max": 4500,
              "rd1000_ref_min": 3300, "rd1000_ref_max": 4500,
              "md2000_ref_min": 3300, "md2000_ref_max": 4500,
              "rd2000_ref_min": 3300, "rd2000_ref_max": 4500,
              "md5000_ref_min": 3300, "md5000_ref_max": 4500,
              "rd5000_ref_min": 3300, "rd5000_ref_max": 4500,
              "md10000_ref_min": 3300, "md10000_ref_max": 4500,
              "rd10000_ref_min": 3300, "rd10000_ref_max": 4500,
              "md20000_ref_min": 3300, "md20000_ref_max": 4500,
              "rd20000_ref_min": 3300, "rd20000_ref_max": 4500,
              "md50000_ref_min": 3300, "md50000_ref_max": 4500,
              "rd50000_ref_min": 3300, "rd50000_ref_max": 4500,
              "md100000_ref_min": 3300, "md100000_ref_max": 4500,
              "rd100000_ref_min": 3300, "rd100000_ref_max": 4500,
              "md200000_ref_min": 3300, "md200000_ref_max": 4500,
              "rd200000_ref_min": 3300, "rd200000_ref_max": 4500,
              "md500000_ref_min": 3300, "md500000_ref_max": 4500,
              "rd500000_ref_min": 3300, "rd500000_ref_max": 4500,
              "md_slope_ref_min": -0.2, "md_slope_ref_max": 1.0,
              "md_intersection_ref_min": 3300, "md_intersection_ref_max": 4500,
              "rd_slope_ref_min": -0.2, "rd_slope_ref_max": 1.0,
              "rd_intersection_ref_min": 3300, "rd_intersection_ref_max": 4500,
              "standard_desviation_md1000_ref_min": 0, "standard_desviation_md1000_ref_max": 150,
              "standard_desviation_rd1000_ref_min": 0, "standard_desviation_rd1000_ref_max": 150,
              "standard_desviation_md2000_ref_min": 0, "standard_desviation_md2000_ref_max": 150,
              "standard_desviation_rd2000_ref_min": 0, "standard_desviation_rd2000_ref_max": 150,
              "standard_desviation_md5000_ref_min": 0, "standard_desviation_md5000_ref_max": 150,
              "standard_desviation_rd5000_ref_min": 0, "standard_desviation_rd5000_ref_max": 150,
              "standard_desviation_md10000_ref_min": 0, "standard_desviation_md20000_ref_max": 150,
              "standard_desviation_rd10000_ref_min": 0, "standard_desviation_rd10000_ref_max": 150,
              "standard_desviation_md20000_ref_min": 0, "standard_desviation_md10000_ref_max": 150,
              "standard_desviation_rd20000_ref_min": 0, "standard_desviation_rd20000_ref_max": 150,
              "standard_desviation_md50000_ref_min": 0, "standard_desviation_md50000_ref_max": 150,
              "standard_desviation_rd50000_ref_min": 0, "standard_desviation_rd50000_ref_max": 150,
              "standard_desviation_md100000_ref_min": 0, "standard_desviation_md100000_ref_max": 350,
              "standard_desviation_rd100000_ref_min": 0, "standard_desviation_rd100000_ref_max": 350,
              "standard_desviation_md200000_ref_min": 0, "standard_desviation_md200000_ref_max": 350,
              "standard_desviation_rd200000_ref_min": 0, "standard_desviation_rd200000_ref_max": 350,
              "standard_desviation_md500000_ref_min": 0, "standard_desviation_md500000_ref_max": 350,
              "standard_desviation_rd500000_ref_min": 0, "standard_desviation_rd500000_ref_max": 350,
              "rpmventpelt_ref_min": 4700, "rpmventpelt_ref_max": 6670,
              "temp25_ref_min": 24, "temp25_ref_max": 26,
              "temp25_2_ref_min": 23, "temp25_2_ref_max": 27,
              "temp37_ref_min": 36, "temp37_ref_max": 38,
              "temp37_2_ref_min": 36, "temp37_2_ref_max": 39.5}


def send_beep():
    if portok != '':
        send_beep = "(beep)"
        send_beep = send_beep.encode("UTF-8")
        ser.write(send_beep)
    else:
        pass


def get_fw_version():
    if portok != '':
        send_fw = "(get_fw_version)".encode('UTF-8')
        ser.write(send_fw)
        while True:
            response = ser.readline()
            if (response is not None) and (type(response) is bytes):
                response_decode = response.decode("UTF-8")
                if "{" in response_decode:
                    if "get_fw_version_fetched" in response_decode:
                        response_diccionario = json.loads(response_decode)
                        version = response_diccionario["version"]
                        placa["firmware_version"] = version
                        break
                    else:
                        placa["firmware_version"] = "2.0.0"
                        break
        print(Fore.CYAN + "Firmware version:", Fore.WHITE + placa["firmware_version"])
    else:
        pass


def conectar_com():
    print(Fore.CYAN + "Connection with the board started: ", end="")
    global ser, portok, port_printer, ser_printer
    portok = ''
    port_printer = ''
    if sys.platform.startswith("win"):
        ports = ["COM%s" % (i + 1) for i in range(256)]
    elif sys.platform.startswith("linux") or sys.platform.startswith("cygwin"):
        ports = glob.glob("/dev/tty[A-Za-z]*")
    elif sys.platform.startswith("darwin"):
        ports = glob.glob("/dev/tty.*")
    else:
        raise EnvironmentError("Unsupported platform")
    for port in ports:
        if port[:11] == "/dev/ttyACM":
            portok = port
            if portok != '':
                ser = serial.Serial(portok, 115200, timeout=10)
    for port in ports:
        if port == "/dev/ttyS2":
            port_printer = port
            if port_printer != '':
                # pass
                ser_printer = serial.Serial(port_printer, 19200, timeout=10)
    if portok != '':
        print(Fore.GREEN + "COM port found")
    else:
        print(Fore.RED + "COM port not found")


def change_temp(temp):
    temp_new = temp * 10
    send = f"(set_sample_temperature {temp_new})"
    send = send.encode("UTF-8")
    if portok != '':
        ser.write(send)
        while True:
            response = ser.readline()
            if (response is not None) and (response != "b'\r\n'") and (type(response) is bytes):
                response_decode = response.decode("UTF-8")
                if "{" in response_decode:
                    if "temperature_changed" in response_decode:
                        response_diccionario = json.loads(response_decode)
                        temporal = response_diccionario["temperature"]
                        placa["start_temperature"] = temporal
                        print(Fore.WHITE + f"Actual temperature (ºC): {temporal} ; ", end="")
                        break
        print(Fore.WHITE + f"Temperature assigned to {temp} ºC")
        sleep(2)
    else:
        print(Fore.RED + "Could not connect")


def test_temp(temp):
    global temp_end
    print(Fore.CYAN + f"Peltier temperature test {temp} ºC started:", Fore.WHITE)
    test_temp = {f"temp{temp}": "Peltier temperature (ºC):"}
    test_temp_2 = {f"temp{temp}_2": "Keep (ºC):"}
    final_temp = False
    temp_new = temp * 10
    temporal = 0
    first_read = False
    reach_30 = False
    first_temporal = 0
    send = f"(set_sample_temperature {temp_new})".encode('UTF-8')
    if portok != '':
        ser.write(send)
        timer_inicio = datetime.now()
        while True:
            timer = datetime.now() - timer_inicio
            timer = timer.total_seconds()
            if timer >= 120:
                values[f"temp{temp}"] = temporal
                print("Timeout error", Fore.RED + str(values[f"temp{temp}"]))
                break
            elif (timer >= 30) and (reach_30 is False):
                if int(first_temporal) == int(temporal):
                    values[f"temp{temp}"] = temporal
                    print("No change", Fore.RED + str(values[f"temp{temp}"]))
                    break
                reach_30 = True
            elif 200 <= temporal:
                values[f"temp{temp}"] = temporal
                print("Too high", Fore.RED + str(values[f"temp{temp}"]))
                break
            elif temporal <= -100:
                values[f"temp{temp}"] = temporal
                print("Too low", Fore.RED + str(values[f"temp{temp}"]))
                break
            else:
                if final_temp is False:
                    response = ser.readline()
                    if (response is not None) and (type(response) is bytes):
                        response_decode = response.decode("UTF-8")
                        if "{" in response_decode:
                            if "temperature_changed" in response_decode:
                                response_diccionario = json.loads(response_decode)
                                if first_read is False:
                                    first_temporal = response_diccionario["temperature"]
                                    first_read = True
                                temporal = response_diccionario["temperature"]
                                print(f"Reaching the temperature... {temporal}", end="\r")
                            elif "temperature_reached" in response_decode:
                                response_diccionario = json.loads(response_decode)
                                temp_end = response_diccionario["temperature"]
                                if (temp - 0.5) <= temp_end <= (temp + 0.5):
                                    values[f"temp{temp}"] = temp_end
                                    comparador_ref(test_temp)
                                    final_temp = True
                    else:
                        print(response)
                else:
                    sleep(3)
                    if placa["firmware_version"] == "2.0.0":
                        ser.write(send)
                    else:
                        send_new = "(get_temperature)".encode('UTF-8')
                        ser.write(send_new)
                    while True:
                        response = ser.readline()
                        if (response is not None) and (type(response) is bytes):
                            response_decode = response.decode("UTF-8")
                            if "{" in response_decode:
                                if ("temperature_changed" in response_decode) or (
                                        "temperature_reached" in response_decode):
                                    response_diccionario = json.loads(response_decode)
                                    temporal = response_diccionario["temperature"]
                                    values[f"temp{temp}_2"] = temporal
                                    comparador_ref(test_temp_2)
                                    break
                        else:
                            print(response)
                    break
    else:
        print(Fore.RED + "Could not connect")


def call_test_rpm():
    print(Fore.CYAN + "Fan test started:", Fore.WHITE, end="")
    if placa["firmware_version"] == "2.0.0" or placa["firmware_version"] == "":
        print(Fore.WHITE + "Old firmware version. Can't read fan speed")
        pass
    else:
        send_fan = "(get_peltier_fan_speed)".encode('UTF-8')
        ser.write(send_fan)
        while True:
            response = ser.readline()
            if (response is not None) and (type(response) is bytes):
                response_decode = response.decode("UTF-8")
                if "{" in response_decode:
                    if "get_peltier_fan_speed_fetched" in response_decode:
                        response_diccionario = json.loads(response_decode)
                        values["rpmventpelt"] = int(response_diccionario["speed"])
                        comparador_ref({"rpmventpelt": "Peltier fan (rpm):"})
                        break
        print("\n", end="")


def call_test_motor():
    print(Fore.CYAN + "Clockwise rotation pump motor test started: ", end="")
    if portok != '':
        send = f"(switch_pump_on 200 10 sip)".encode('UTF-8')
        ser.write(send)
        print(Fore.WHITE + "Data send to motor")
    else:
        print(Fore.RED + "Could not connect")


def test_impresora(test_version, day, hour):
    print(Fore.CYAN + "Printer test started: ", end="")
    fw = placa["firmware_version"]
    if port_printer != '':
        send_printer = f"Test version {test_version}\n".encode('UTF-8')
        ser_printer.write(send_printer)
        send_printer = f"{day} - {hour}\n".encode('UTF-8')
        ser_printer.write(send_printer)
        send_printer = f"Firmware version: {fw}\n".encode('UTF-8')
        ser_printer.write(send_printer)
        send_printer = f"{num_errors}/{num_results} {test_result}\n".encode('UTF-8')
        ser_printer.write(send_printer)
        send_printer = "\n".encode('UTF-8')
        for i in range(3):
            ser_printer.write(send_printer)
        print(Fore.WHITE + "Data send to printer")
    else:
        print(Fore.RED + "Printer COM not found")


def test_luz():
    print(Fore.CYAN + "LED light test started:", Fore.WHITE)
    time_int = [2000, 3000, 2000, 8000, 3000, 8000, 4000, 11000]
    # corriente = [100, 70, 100, 100, 75, 100, 107, 100]
    corriente = [100, 70, 100, 100, 75, 100, 85, 100]
    long_onda = [340, 560, 670, 600, 535, 505, 635, 405]
    if portok != '':
        for i in range(8):
            send = f"(light_reading {i} {corriente[i]} {time_int[i]})"
            send = send.encode("UTF-8")
            ser.write(send)
            while True:
                response = ser.readline()
                if (response is not None) and (type(response) is bytes):
                    response_decode = response.decode("UTF-8")
                    if "{" in response_decode:
                        try:
                            response_diccionario = json.loads(response_decode)
                        except Exception as e:
                            print(e)
                            print(response)
                            print(response.decode("UTF-8"))
                        if response_diccionario["type"] == "new_reading":
                            values["mp_" + str(i)] = response_diccionario["photodiode_1"]
                            values["rp_" + str(i)] = response_diccionario["photodiode_2"]
                            break
                        elif response_diccionario["type"] == "light_reading_timed_out":
                            values["mp_" + str(i)] = 0
                            values["rp_" + str(i)] = 0
                            break
        test_leds = ("rp_0", "mp_0", "rp_1", "mp_1", "rp_2", "mp_2", "rp_3", "mp_3", "rp_4",
                     "mp_4", "rp_5", "mp_5", "rp_6", "mp_6", "rp_7", "mp_7")
        print("+-----------------------------------------------------------------------+")
        print("| LED  Wavelenght  Reference Photodiode  Main Photodiode  Current  Time |")
        print("|-----------------------------------------------------------------------|")
        for key in test_leds:
            if key[:2] == "rp":
                key2 = "mp" + key[2:]
                londa = str(long_onda[int(key[-1])])
                prelargo = len(str(values[key]))
                first_line = "| " + key[-1] + 8 * " " + londa + 10 * " "
                if (ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]) and (
                        values[key] <= values[key2]):
                    values_result[key + "_result"] = True
                    print(Fore.WHITE + (first_line), Fore.GREEN + str(values[key]), end="")
                else:
                    values_result[key + "_result"] = False
                    print(Fore.WHITE + (first_line), Fore.RED + str(values[key]), end="")
            else:
                key3 = "rp" + key[2:]
                largo = 26 - len(str(values[key])) - prelargo
                tint = str(time_int[int(key[-1])])
                current = str(corriente[int(key[-1])])
                second_line = (8 * " " + current + (11 - len(tint) - len(current)) * " " + tint + " |")
                if (ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]) and (
                        values[key] >= values[key3]):
                    values_result[key + "_result"] = True
                    print(largo * " " + Fore.GREEN + str(values[key]), Fore.WHITE + second_line)
                else:
                    values_result[key + "_result"] = False
                    print(largo * " " + Fore.RED + str(values[key]), Fore.WHITE + second_line)
        print("+-----------------------------------------------------------------------+")
    else:
        print(Fore.RED + "Could not connect")


def test_oscuridad():
    print(Fore.CYAN + "LED dark test started:", Fore.WHITE)
    if portok != '':
        oscuridad = {"1000": 50, "2000": 50, "5000": 50, "10000": 20, "20000": 20, "50000": 10, "100000": 10,
                     "200000": 5, "500000": 5}
        lista_md = []
        lista_rd = []
        lista_std = []
        for i in oscuridad:
            for n in range(oscuridad[i]):
                print(Fore.WHITE + f"Working in LED dark test time {i}: iteration {n}", end="\r")
                send = f"(read_photodiode_values {i})"
                send = send.encode("UTF-8")
                ser.write(send)
                while True:
                    response = ser.readline()
                    if (response is not None) and (type(response) is bytes):
                        response_decode = response.decode("UTF-8")
                        if "{" in response_decode:
                            try:
                                response_diccionario = json.loads(response_decode)
                            except Exception as e:
                                print(e)
                                print(response)
                                print(response.decode("UTF-8"))
                            if response_diccionario["type"] == "new_reading":
                                lista_md.append(response_diccionario["photodiode_1"])
                                lista_rd.append(response_diccionario["photodiode_2"])
                                break
                            elif response_diccionario["type"] == "light_reading_timed_out":
                                lista_md.append(0)
                                lista_rd.append(0)
                                print("\r")
                                print(Fore.RED + "Light reading timed out", Fore.WHITE, end="\r")
                                print("\r")
                                break
            values["md" + str(i)] = int("%.f" % (sum(lista_md) / len(lista_md)))
            lista_std.append(round(np.std(lista_md), 2))
            values["rd" + str(i)] = int("%.f" % (sum(lista_rd) / len(lista_rd)))
            lista_std.append(round(np.std(lista_rd), 2))
            lista_md = []
            lista_rd = []
        test_dark = ("rd1000", "standard_desviation_rd1000", "md1000", "standard_desviation_md1000",
                     "rd2000", "standard_desviation_rd2000", "md2000", "standard_desviation_md2000",
                     "rd5000", "standard_desviation_rd5000", "md5000", "standard_desviation_md5000",
                     "rd10000", "standard_desviation_rd10000", "md10000", "standard_desviation_md10000",
                     "rd20000", "standard_desviation_rd20000", "md20000", "standard_desviation_md20000",
                     "rd50000", "standard_desviation_rd50000", "md50000", "standard_desviation_md50000",
                     "rd100000", "standard_desviation_rd100000", "md100000", "standard_desviation_md100000",
                     "rd200000", "standard_desviation_rd200000", "md200000", "standard_desviation_md200000",
                     "rd500000", "standard_desviation_rd500000", "md500000", "standard_desviation_md500000")
        print("+---------------------------------------------------------------------+")
        print("| Time  Reference Photodiode  Desviation  Main Photodiode  Desviation |")
        print("|---------------------------------------------------------------------|")
        values["standard_desviation_md1000"] = lista_std[0]
        values["standard_desviation_rd1000"] = lista_std[1]
        values["standard_desviation_md2000"] = lista_std[2]
        values["standard_desviation_rd2000"] = lista_std[3]
        values["standard_desviation_md5000"] = lista_std[4]
        values["standard_desviation_rd5000"] = lista_std[5]
        values["standard_desviation_md10000"] = lista_std[6]
        values["standard_desviation_rd10000"] = lista_std[7]
        values["standard_desviation_md20000"] = lista_std[8]
        values["standard_desviation_rd20000"] = lista_std[9]
        values["standard_desviation_md50000"] = lista_std[10]
        values["standard_desviation_rd50000"] = lista_std[11]
        values["standard_desviation_md100000"] = lista_std[12]
        values["standard_desviation_rd100000"] = lista_std[13]
        values["standard_desviation_md200000"] = lista_std[14]
        values["standard_desviation_rd200000"] = lista_std[15]
        values["standard_desviation_md500000"] = lista_std[16]
        values["standard_desviation_rd500000"] = lista_std[17]
        for key in test_dark:
            index = list(test_dark).index(key)
            if key[:2] == "rd":
                linea_1 = "| " + key[2:] + (12 - len(key[2:])) * " "
                prelargo_1 = len(str(values[key]))
                """
                if ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]:
                    values_result[key + "_result"] = True
                    print(Fore.WHITE + (linea_1), Fore.GREEN + str(values[key]), end="")
                else:
                    values_result[key + "_result"] = False
                    print(Fore.WHITE + (linea_1), Fore.RED + str(values[key]), end="")
                """
                print(Fore.WHITE + (linea_1), str(values[key]), end="")
            elif key[:22] == "standard_desviation_rd":
                largo_1 = 22 - len(str(values[key])) - prelargo_1
                if key[22:] in ("200000", "500000"):
                    if ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]:
                        values_result[key + "_result"] = True
                        print(Fore.GREEN + (largo_1 * " " + str(values[key])), end="")
                    else:
                        values_result[key + "_result"] = False
                        print(Fore.RED + (largo_1 * " " + str(values[key])), end="")
                else:
                    print((largo_1 * " " + str(values[key])), end="")
            elif key[:2] == "md":
                prelargo_2 = len(str(values[key]))
                linea_2 = (21 - largo_1) * " "
                """
                if ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]:
                    values_result[key + "_result"] = True
                    print(Fore.WHITE + (linea_2), Fore.GREEN + str(values[key]), end="")
                else:
                    values_result[key + "_result"] = False
                    print(Fore.WHITE + (linea_2), Fore.RED + str(values[key]), end="")
                """
                print(Fore.WHITE + (linea_2), str(values[key]), end="")
            else:
                largo_2 = 22 - len(str(values[key])) - prelargo_2
                if key[22:] in ("200000", "500000"):
                    if ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]:
                        values_result[key + "_result"] = True
                        print(Fore.GREEN + (largo_2 * " " + str(values[key])), Fore.WHITE + "|")
                    else:
                        values_result[key + "_result"] = False
                        print(Fore.RED + (largo_2 * " " + str(values[key])), Fore.WHITE + "|")
                else:
                    print((largo_2 * " " + str(values[key])), Fore.WHITE + "|")
        print("+---------------------------------------------------------------------+")

        num = 0
        list_count_dark_md = []
        list_count_dark_rd = []
        list_int_time_dark = []
        con_pico = (4.096 * 87.5e-12) / (2 ** 20)
        count_zero = 4096
        for key in oscuridad:
            list_int_time_dark.append(int(key))
            list_count_dark_md.append((values[f"md{key}"] - count_zero) * con_pico)
            list_count_dark_rd.append((values[f"rd{key}"] - count_zero) * con_pico)
        coeffs_md = np.polyfit(np.array(list_int_time_dark), np.array(list_count_dark_md) * 1e15, 1)
        coeffs_rd = np.polyfit(np.array(list_int_time_dark), np.array(list_count_dark_rd) * 1e15, 1)
        list_name_coeffs = ["rd_slope", "rd_intersection", "md_slope", "md_intersection"]
        list_coeffs = [round(coeffs_rd[0] * 1000, 2),
                       int(round(np.poly1d(coeffs_rd).c[-1] * 1e-15 / con_pico + count_zero, 0)),
                       round(coeffs_md[0] * 1000, 2),
                       int(round(np.poly1d(coeffs_md).c[-1] * 1e-15 / con_pico + count_zero, 0))]
        print_list = ["Ref. Photodiode slope: ", "; intersection: ", "\nMain Photodiode slope: ", "; intersection: "]
        for i in range(len(list_coeffs)):
            name_coef = list_name_coeffs[i]
            value_coef = list_coeffs[i]
            values[name_coef] = value_coef
            if ref_values[name_coef + "_ref_min"] <= values[name_coef] <= ref_values[name_coef + "_ref_max"]:
                values_result[name_coef + "_result"] = True
                print(Fore.WHITE + print_list[i], Fore.GREEN + str(values[name_coef]), end="")
            else:
                values_result[name_coef + "_result"] = False
                print(Fore.WHITE + print_list[i], Fore.RED + str(values[name_coef]), end="")
        print("\r\n", end="")

    else:
        print(Fore.RED + "Could not connect")


def close_com():
    if portok != '':
        ser.close()
    else:
        pass


def comparador_ref(test_dict):
    for key in test_dict:
        if ref_values[key + "_ref_min"] <= values[key] <= ref_values[key + "_ref_max"]:
            values_result[key + "_result"] = True
            if type(test_dict[key]) == str:
                print(Fore.WHITE + test_dict[key], Fore.GREEN + str(values[key]), Fore.WHITE + "; ", end="")
            else:
                print(Fore.WHITE + (key + ": "), Fore.GREEN + str(values_result[key + "_result"]))
        else:
            values_result[key + "_result"] = False
            if type(test_dict[key]) == str:
                print(Fore.WHITE + test_dict[key], Fore.RED + str(values[key]), Fore.WHITE + "; ", end="")
            else:
                print(Fore.WHITE + (key + ": "), Fore.RED + str(values_result[key + "_result"]))


def test_result():
    global num_errors, num_results, test_result
    values_send = {}
    values_send_num = 0
    test_dark_no = ("rd1000", "standard_desviation_rd1000", "md1000", "standard_desviation_md1000",
                    "rd2000", "standard_desviation_rd2000", "md2000", "standard_desviation_md2000",
                    "rd5000", "standard_desviation_rd5000", "md5000", "standard_desviation_md5000",
                    "rd10000", "standard_desviation_rd10000", "md10000", "standard_desviation_md10000",
                    "rd20000", "standard_desviation_rd20000", "md20000", "standard_desviation_md20000",
                    "rd50000", "standard_desviation_rd50000", "md50000", "standard_desviation_md50000",
                    "rd100000", "standard_desviation_rd100000", "md100000", "standard_desviation_md100000",
                    "rd200000", "md200000", "rd500000", "md500000")
    for key in values:
        if key not in test_dark_no:
            # values_send[key] = values[key]
            values_send_num += 1
    count_nok = 0
    for key in values_result:
        if values_result[key] == False:
            count_nok += 1
    if placa["firmware_version"] == "2.0.0" or placa["firmware_version"] == "":
        if count_nok == 1:
            placa["test_result"] = True
            print(Fore.CYAN + "Test result:", Fore.GREEN + str(count_nok - 1),
                  Fore.WHITE + "errors found of " + str(values_send_num) + " results ;", Fore.GREEN + "TEST PASSED",
                  Fore.WHITE + "")
            num_errors = str(count_nok - 1)
            num_results = str(values_send_num)
            test_result = "TEST PASSED"
            try:
                send_beep()
            except:
                print(Fore.RED + "Could not connect")
        else:
            placa["test_result"] = False
            print(Fore.CYAN + "Test result:", Fore.RED + str(count_nok - 1),
                  Fore.WHITE + "errors found of " + str(values_send_num) + " results ;", Fore.RED + "TEST FAILED",
                  Fore.WHITE + "")
            num_errors = str(count_nok - 1)
            num_results = str(values_send_num)
            test_result = "TEST FAILED"
            try:
                send_beep()
                sleep(0.5)
                send_beep()
            except:
                print(Fore.RED + "Could not connect")
    else:
        if count_nok == 0:
            placa["test_result"] = True
            print(Fore.CYAN + "Test result:", Fore.GREEN + str(count_nok),
                  Fore.WHITE + "errors found of " + str(values_send_num) + " results ;", Fore.GREEN + "TEST PASSED",
                  Fore.WHITE + "")
            num_errors = str(count_nok)
            num_results = str(values_send_num)
            test_result = "TEST PASSED"
            try:
                send_beep()
            except:
                print(Fore.RED + "Could not connect")
        else:
            placa["test_result"] = False
            print(Fore.CYAN + "Test result:", Fore.RED + str(count_nok),
                  Fore.WHITE + "errors found of " + str(values_send_num) + " results ;", Fore.RED + "TEST FAILED",
                  Fore.WHITE + "")
            num_errors = str(count_nok)
            num_results = str(values_send_num)
            test_result = "TEST FAILED"
            try:
                send_beep()
                sleep(0.5)
                send_beep()
            except:
                print(Fore.RED + "Could not connect")


def guardar_ficheros(day, hour):
    name_file = placa["board_serial_number"] + "_" + day.replace("/", "_") + "__" + hour.replace(":", "_")
    if not os.path.exists(ruta_ficheros):
        os.makedirs(ruta_ficheros)
    with open(ruta_ficheros + "/" + name_file + ".json", "w") as file:
        placa["date"] = day
        placa["time"] = hour
        placa.update(values)
        placa.update(values_result)
        json.dump(placa, file)


def wait_for_enter():
    input()
    print("\033[F\033[K", end="")


def main():
    os.system("clear")
    # placa["board_serial_number"] = input("Enter the board serial number:\n")
    # placa["board_work_type"] = input("Enter the work done in the board:\n")
    test_version = placa["test_version"]
    now = datetime.now()
    day = "{:02d}/{:02d}/{:4d}".format(now.day, now.month, now.year)
    hour = "{:02d}:{:02d}:{:02d}".format(now.hour, now.minute, now.second)
    print(Fore.CYAN + f"Test version {test_version} - {day} - {hour}")
    sleep(5)
    conectar_com()
    get_fw_version()
    temp_inicio2 = datetime.now()
    change_temp(25)
    test_oscuridad()
    call_test_rpm()
    call_test_motor()

    thread = threading.Thread(target=wait_for_enter)
    thread.daemon = True
    thread.start()
    print("Waiting up to 30 seconds or press Enter to continuo...")
    thread.join(timeout=30)

    test_luz()
    sleep(1)
    test_temp(25)
    temp37_25_duration = datetime.now() - temp_inicio2
    temp37_25_duration = "%s" % str(temp37_25_duration).split('.')[0]
    placa["time_37_25"] = f"{temp37_25_duration}"
    print(f"Time: {temp37_25_duration}")
    temp_inicio = datetime.now()
    test_temp(37)
    temp25_37_duration = datetime.now() - temp_inicio
    temp25_37_duration = "%s" % str(temp25_37_duration).split('.')[0]
    placa["time_25_37"] = f"{temp25_37_duration}"
    print(f"Time: {temp25_37_duration}")
    test_result()
    # guardar_ficheros(day, hour)
    test_impresora(test_version, day, hour)
    close_com()


if __name__ == "__main__":
    main()
