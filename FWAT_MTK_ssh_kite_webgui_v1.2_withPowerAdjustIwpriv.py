# -*- coding: utf-8 -*-
# @Time    : 2022/10/10 17:17
# @Author  : Ethan
# @FileName: eagle.py
# version  : add ATECHOFFSET to adjust power funciton
# tx power verification add 'ated -i ra0 -c "sync eeprom all" ', buffermode=2 and switch channel
"""for MTK eagle platform
    """

from __future__ import division
from openpyxl import load_workbook
from parameters import IQ_IP, IQ_PORT, IQ_ROUT, EVM_AG, EVM_N, EVM_AC, EVM_AX, RL, \
        IQ_IP_INTERFERE, IQ_PORT_INTERFERE, IQ_ROUT_INTERFERE, PATHLOSS_WANGTED, \
        PATHLOSS_INTERFERE, DUT_IP, DUT_SSH_PORT, DUT_USERNAME, DUT_PASSWORD, \
        DUT_COM, DUT_BAUDRATE, EXT1, EXT2, EXT3, ID_2G, ID_5G_LOW, ID_5G_HIGH, ID_6G_LOW, ID_6G_HIGH, PHYID_2G, \
        PHYID_5G_LOW, PHYID_5G_HIGH, PHYID_6G_LOW, PHYID_6G_HIGH, LOG_ENABLE, CALI_2G, CALI_5G, CALI_6G, AUTO_ADJUST_POWER, \
        accuracy_limit_left, accuracy_limit_right, RX_PACKETS, RX_DYNAMIC, CALI_2G_POWER, \
        CALI_5G_POWER, CALI_6G_POWER, CALI_TSSI
# from iq import IQxel
import os
import pyvisa
import paramiko
import time
from colorama import init, Fore, Style
import csv
import re
import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import linregress
import logging
logger = logging.getLogger()

# GEN TIME
now_time = time.strftime("%Y%m%d%H%M%S", time.localtime())
# logger.debug(now_time)
logger.setLevel(logging.DEBUG)  # logger的总开关，只有大于Debug的日志才能被logger对象处理

# 第二步，创建一个handler，用于写入日志文件
file_handler = logging.FileHandler('./log/log_' + now_time + '.txt', mode='w')
file_handler.setLevel(logging.DEBUG)  # 输出到file的log等级的开关
# 创建该handler的formatter
file_handler.setFormatter(
    logging.Formatter(
        fmt='%(asctime)s - %(filename)s[line:%(lineno)d] - %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S')
)
# 添加handler到logger中
logger.addHandler(file_handler)

# 第三步，创建一个handler，用于输出到控制台
console_handler = logging.StreamHandler()
if LOG_ENABLE == '1':
    console_handler.setLevel(logging.DEBUG)  # 输出到控制台的log等级的开关
else:
    console_handler.setLevel(logging.INFO)  # 输出到控制台的log等级的开关
# 创建该handler的formatter
console_handler.setFormatter(
    logging.Formatter(
        fmt='%(asctime)s - %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S')
)
logger.addHandler(console_handler)


def __isset__(v):
    try:
        type(eval(v))
    except:
        return 0
    else:
        return 1


class IQxel:
    def __init__(self, ip, visaDLL=None, *args):
        self.ip = ip
        # self.visaDLL = 'C:\windows\system32\visa64.dll' if visaDLL is None else visaDLL
        self.address = 'TCPIP0::%s::hislip0::INSTR' % self.ip
        # self.resourceManager = visa.ResourceManager(self.visaDLL)
        self.resourceManager = pyvisa.ResourceManager()
        self.instance = self.resourceManager.open_resource(self.address)

    def close(self):
        if self.instance is not None:
            self.resourceManager.close()
            self.instance = None
        else:
            exit(1)

    def __formats__(self, format_spec: object) -> object:
        """
        format the result
        :param format_spec:
        :return:
        """
        self.format_spec = format_spec
        format_spec = float(format_spec)
        format_spec = '{:.3f}'.format(format_spec)
        return format_spec

    def save_image(self, imagname, fmt):
        """
        if save image
        :param imagname:
        :param fmt:
        :return:
        """
        assert fmt in ['jpg', 'png'], 'Invalid postfix of image'
        logger.debug('MMEM:STOR:IMAG "%s.%s"' % (imagname, fmt))
        self.instance.write('MMEM:STOR:IMAG "%s.%s"' % (imagname, fmt))

    def reset(self):
        self.instance.write('*RST')
        self.instance.write('CLE:ALL')

    @property
    def read_idn(self):
        idn = self.instance.query('*IDN?')
        logger.debug(idn)
        iq_model = idn.split(',')[1]
        logger.debug(iq_model)
        iq_model = iq_model[1]
        logger.debug(iq_model)
        IQ_PORT_model = IQ_PORT.isdigit()
        logger.debug(IQ_PORT_model)
        if iq_model == 'IQXEL' and IQ_PORT_model is True:
            mw = ''
        elif iq_model == 'IQXEL-M' and IQ_PORT_model is False:
            mw = ''
        elif iq_model == 'IQXEL-MW' and IQ_PORT_model is False:
            mw = 'M'
        elif iq_model == 'IQXEL-M2W' and IQ_PORT_model is False:
            mw = ''
        elif iq_model == 'IQXEL-MX' and IQ_PORT_model is False:
            mw = ''
        else:
            mw = ''
        logger.debug(mw)
        return mw

    def set_pathloss(self, pathloss):
        """
        set pathloss, needs to change to support to 8x8 or any path
        2019-11-15 support for any path
        :return:
        """
        pathloss_list = []
        with open(pathloss) as f:
            pathloss = csv.reader(f)
            for path_loss in pathloss:
                logger.debug(path_loss)
                pathloss_list.append(path_loss)
            # write pathloss to iq
            rows = [row for row in pathloss_list]
            path_num = len(rows[0]) - 1
            for path in range(path_num):
                logger.debug(path)
                self.instance.write(
                    'MEM:TABLE "' + str(path) + '"; MEM:TABLE:DEFINE "FREQ,LOSS"')
                for path_loss in pathloss_list:
                    channel = path_loss[0]
                    pathloss = path_loss[path + 1]
                    logger.debug(pathloss)
                    self.instance.write('MEM:TABLE "' + str(path) + '";MEMory:TABLe:INSert:POINt %s MHz,%s' %
                                        (channel, pathloss))
                self.instance.write('MEMory:TABLe "' +
                                    str(path) + '";MEMory:TABLe:STORe')

    def use_pathloss(self, mw, chain):
        self.instance.write('%sVSA%s;RFC:USE "%s",RF%s' %
                            (mw, IQ_ROUT, chain, IQ_PORT))
        self.instance.write('%sVSA%s;RFC:STAT  ON,RF%s' %
                            (mw, IQ_ROUT, IQ_PORT))
        self.instance.write('%sVSG%s;RFC:USE "%s",RF%s' %
                            (mw, IQ_ROUT, chain, IQ_PORT))
        self.instance.write('%sVSG%s;RFC:STAT  ON,RF%s' %
                            (mw, IQ_ROUT, IQ_PORT))

    def vsa(self, mw, mode, bw, rates, channel, target_power):
        # print(mw, IQ_ROUT, IQ_PORT, IQ_ROUT)
        self.instance.write('%sROUT%s;PORT:RES RF%s,VSA%s' %
                            (mw, IQ_ROUT, IQ_PORT, IQ_ROUT))
        self.instance.write('CHAN1;WIFI')
        self.instance.write('VSA1;TRIG:SOUR VIDeo')
        logger.debug(channel)
        channels = int(channel) * 1000000
        logger.debug(channels)
        self.instance.write('%sVSA%s;FREQ:cent %s' %
                            (mw, IQ_ROUT, str(channels)))
        if RL == '1':
            self.instance.query_ascii_values(
                '%sVSA%s;RLEVel:AUTO;*wai;*opc?' % (mw, IQ_ROUT))
        else:
            rlevel = int(target_power) + 12
            logger.debug(str(rlevel))
            self.instance.query_ascii_values(
                '%sVSA%s;RLEV %d;*wai;*opc?' % (mw, IQ_ROUT, rlevel))
        if int(bw) > 160:
            sampling_rate = 480000000
        else:
            sampling_rate = 240000000
        self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
        if mode == '11b':
            capture_time = (32 - float(rates) * 2) / 1000
            standard = 'DSSS'
            mask_limit = 'AUTO'
        elif mode == '11g' or mode == '11a':
            capture_time = (13.2 - float(rates) * 3 / 16) / 1000
            # capture_time = 0.009
            standard = 'OFDM'
            mask_limit = 'AUTO'
        elif mode == '11n':
            capture_time = (12.5 - float(rates) / 2) / 1000
            # capture_time = 0.009
            standard = 'OFDM'
            mask_limit = 'AUTO'
        elif mode == '11ac':
            # capture_time = (8 - float(rates) * 2 / 3) / 1000
            capture_time = 0.005
            standard = 'OFDM'
            mask_limit = 'AUTO'
        elif mode == '11ax':
            # capture_time = (9 - float(rates) * 2 / 3) / 1000
            capture_time = 0.0025
            standard = 'OFDM'
            mask_limit = '11AX'
        elif mode == '11be':
            # capture_time = (9 - float(rates) * 2 / 3) / 1000
            capture_time = 0.0025
            standard = 'OFDM'
            mask_limit = '11BE'
        else:
            capture_time = 0.01
            standard = 'OFDM'
            mask_limit = 'AUTO'
        if mode == '11a' and EVM_AG == '1':
            channel_estimation = 'DATA'
        elif mode == '11g' and EVM_AG == '1':
            channel_estimation = 'DATA'
        elif mode == '11n' and EVM_N == '1':
            channel_estimation = 'DATA'
        elif mode == '11ac' and EVM_AC == '1':
            channel_estimation = 'DATA'
        elif mode == '11ax' and EVM_AX == '1':
            channel_estimation = 'DATA'
        elif mode == '11be' and EVM_AX == '1':
            channel_estimation = 'DATA'
        else:
            channel_estimation = 'LTF'
        capture_time = self.__formats__(capture_time)
        logger.debug('Captime: ' + str(capture_time))
        self.instance.write('CHAN1;WIFI;CONF:STAN %s' % standard)
        self.instance.write('CHAN1;WIFI;CONF:OFDM:CEST %s' %
                            channel_estimation)
        self.instance.write('CHAN1;WIFI;CONF:SPEC:HLIM:TYPE %s' % mask_limit)
        self.instance.write('VSA%s;CAPT:TIME %s' % (IQ_ROUT, capture_time))

    def analysis(self, mode, rates):
        """
        let iq get the data and analysis
        :return:
        """
        self.instance.write(
            'CHAN1;VSA%s ;init;WIFI;calc:pow 0, 2;calc:txq 0, 2;calc:ccdf 0, 2;calc:ramp 0, 2;calc:spec 0, 2;' % IQ_ROUT)
        # self.instance.write('VSA%s ;init' % IQ_ROUT)
        # self.instance.write('WIFI')
        # status_pwr = self.instance.query_ascii_values('calc:pow 0, 2;*wai;*opc?')
        # logger.debug(status_pwr)
        # status_txq = self.instance.query_ascii_values('calc:txq 0, 2;*wai;*opc?')
        # logger.debug(status_txq)
        # status_ccdf = self.instance.query_ascii_values('calc:ccdf 0, 2;*wai;*opc?')
        # logger.debug(status_ccdf)
        # status_ramp = self.instance.query_ascii_values('calc:ramp 0, 2;*wai;*opc?')
        # logger.debug(status_ramp)
        # status_spec = self.instance.query_ascii_values('calc:spec 0, 2;*wai;*opc?')
        # logger.debug(status_spec)
        # status = 0
        # print(status_pwr,type(status_pwr),status_pwr[0],type(status_pwr[0]))
        # while status_pwr[0] != 1.0 or status_txq[0] != 1.0 or status_spec[0] != 1.0 or status_ramp[0] != 1.0 or \
        #         status_ccdf[0] != 1.0:
        #     status_pwr = self.instance.query_ascii_values('calc:pow 0, 2;*wai;*opc?')
        #     logger.debug(status_pwr)
        #     status_txq = self.instance.query_ascii_values('calc:txq 0, 2;*wai;*opc?')
        #     logger.debug(status_txq)
        #     status_ccdf = self.instance.query_ascii_values('calc:ccdf 0, 2;*wai;*opc?')
        #     logger.debug(status_ccdf)
        #     status_ramp = self.instance.query_ascii_values('calc:ramp 0, 2;*wai;*opc?')
        #     logger.debug(status_ramp)
        #     status_spec = self.instance.query_ascii_values('calc:spec 0, 2;*wai;*opc?')
        #     logger.debug(status_spec)
        #     status += 1
        #     if status > 2:
        #         logger.error('No capture data for segment!')
        #         break
        if mode == '11b':
            wait_time = (32 - float(rates) * 2) / 10
        elif mode == '11g' or mode == '11a':
            wait_time = (13.2 - float(rates) * 3 / 16) / 10
        elif mode == '11n':
            wait_time = (12 - float(rates) * 10 / 7) / 10
        elif mode == '11ac':
            wait_time = (8 - float(rates) * 2 / 3) / 10
        elif mode == '11ax':
            wait_time = (9 - float(rates) * 2 / 3) / 10
        elif mode == '11be':
            wait_time = (9 - float(rates) * 2 / 3) / 10
        else:
            wait_time = 1
        # wait_time = self.__formats__(wait_time)
        wait_time = 5
        time.sleep(wait_time)
        logger.debug('wait...' + str(wait_time))

    def get_power(self, stream, target_power, spec_pwr):
        """
        get power
        :return:
        """
        data_pwr = self.instance.query_ascii_values(
            'WIFI;FETC:SEGM:POW:SIGN%s:AVER?' % str(stream))
        logger.debug(data_pwr)
        if data_pwr[0] == 0.0:
            avg_power = data_pwr[1]
            logger.debug(avg_power)
            avg_power = self.__formats__(avg_power)
            delta_pwr = abs(float(avg_power) - float(target_power))
            logger.debug(delta_pwr)
            if float(delta_pwr) > float(spec_pwr):
                logger.info('Power:               ' + Fore.RED +
                            avg_power + Style.RESET_ALL + 'dBm')
                result_pwr = 'Fail'
            else:
                logger.info('Power:               ' + Fore.BLUE +
                            avg_power + Style.RESET_ALL + 'dBm')
                result_pwr = 'Pass'
        else:
            logger.error('Error: ' + str(data_pwr[0]))
            avg_power = 'NA'
            result_pwr = 'NA'
        return avg_power, result_pwr
    
    def get_peak_power(self, stream):
        """
        get peak power
        FETCh:SEGMent{1:10000}:POWer:PEAK[:SIGNal{1:8}]:AVERage?
        :return:
        """
        data_pwr = self.instance.query_ascii_values(
            'WIFI;FETC:SEGM:POW:PEAK:SIGN%s:AVER?' % str(stream))
        logger.debug(data_pwr)
        if data_pwr[0] == 0.0:
            peak_power = data_pwr[1]
            logger.debug(peak_power)
            peak_power = self.__formats__(peak_power)
        return peak_power

    def get_evm(self, mode, spec_evm, evm_margin):
        """
        get evm
        :return:
        """
        if mode == '11b':
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:DSSS:AVER?')
        else:
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:OFDM:AVER?')
        if data_txq[0] == 0.0:
            avg_evm = data_txq[1]
            avg_evm = self.__formats__(avg_evm)
            peak_evm = data_txq[2]
            peak_evm = self.__formats__(peak_evm)
            spec_evm = float(spec_evm) - float(evm_margin)
            if float(avg_evm) > float(spec_evm):
                logger.info('EVM:                 ' + Fore.RED +
                            avg_evm + Style.RESET_ALL + 'dB')
                result_evm = 'Fail'
            else:
                logger.info('EVM:                 ' + Fore.BLUE +
                            avg_evm + Style.RESET_ALL + 'dB')
                result_evm = 'Pass'
            logger.info('EVM Peak:            ' + peak_evm + 'dB')
        else:
            logger.error('Error: ' + str(data_txq[0]))
            avg_evm = 'NA'
            result_evm = 'NA'
        return avg_evm, result_evm

    def get_ppm(self, mode, spec_symbol_clock_error):
        """
        get ppm
        :return:
        """
        if mode == '11b':
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:DSSS:AVER?')
        else:
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:OFDM:AVER?')
        if data_txq[0] == 0.0:
            if mode == '11b':
                symbol_clock_error = data_txq[6]
            else:
                symbol_clock_error = data_txq[4]
            symbol_clock_error = self.__formats__(symbol_clock_error)
            if abs(float(symbol_clock_error)) > abs(float(spec_symbol_clock_error)):
                logger.info('Symbol Clock Error:  ' + Fore.RED +
                            symbol_clock_error + Style.RESET_ALL + 'ppm')
                result_symbol_clock_error = 'Fail'
            else:
                logger.info('Symbol Clock Error:  ' + Fore.BLUE +
                            symbol_clock_error + Style.RESET_ALL + 'ppm')
                result_symbol_clock_error = 'Pass'
        else:
            logger.error('Error: ' + str(data_txq[0]))
            symbol_clock_error = 'NA'
            result_symbol_clock_error = 'NA'
        return symbol_clock_error, result_symbol_clock_error

    def get_lo_leakage(self, mode, spec_lo_leakage):
        """
        get LO leakage
        :return:
        """
        if mode == '11b':
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:DSSS:AVER?')
        else:
            data_txq = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:TXQ:OFDM:AVER?')
        if data_txq[0] == 0.0:
            if mode == '11b':
                lo_leakage = data_txq[7]
            else:
                lo_leakage = data_txq[5]
            lo_leakage = self.__formats__(lo_leakage)
            # spec_lo_leakage = -15
            if abs(float(lo_leakage)) < abs(float(spec_lo_leakage)):
                logger.info('LO Leakage:          ' + Fore.RED +
                            lo_leakage + Style.RESET_ALL + 'dB')
                result_lo_leakage = 'Fail'
            else:
                logger.info('LO Leakage:          ' + Fore.BLUE +
                            lo_leakage + Style.RESET_ALL + 'dB')
                result_lo_leakage = 'Pass'
        else:
            logger.error('Error: ' + str(data_txq[0]))
            lo_leakage = 'NA'
            result_lo_leakage = 'NA'
        return lo_leakage, result_lo_leakage

    def get_mask(self, spec_mask):
        """
        get mask
        :return:
        """
        data_mask = self.instance.query_ascii_values(
            'WIFI;FETC:SEGM:SPEC:AVER:VIOL?')
        if data_mask[0] == 0.0:
            mask = data_mask[1]
            mask = self.__formats__(mask)
            # spec_mask = 5.12
            if abs(float(mask)) > float(spec_mask):
                logger.info('Mask:                ' + Fore.RED +
                            mask + Style.RESET_ALL + '%')
                result_mask = 'Fail'
            else:
                logger.info('Mask:                ' + Fore.BLUE +
                            mask + Style.RESET_ALL + '%')
                result_mask = 'Pass'
        else:
            logger.error('Error: ' + str(data_mask[0]))
            mask = 'NA'
            result_mask = 'NA'
        return mask, result_mask

    def get_obw(self, bw, spec_obw_20M, spec_obw_40M, spec_obw_80M, spec_obw_160M, spec_obw_320M):
        """
        get obw
        :return:
        """
        data_obw = self.instance.query_ascii_values(
            'WIFI;FETC:SEGM:SPEC:AVER:OBW?')
        if data_obw[0] == 0.0:
            obw = data_obw[1]
            obw = self.__formats__(obw)
            obw = round(float(obw) / 1000000, 3)
            if bw == '80':
                spec_obw = spec_obw_80M
            elif bw == '40':
                spec_obw = spec_obw_40M
            elif bw == '160':
                spec_obw = spec_obw_160M
            elif bw == '320':
                spec_obw = spec_obw_320M
            else:
                spec_obw = spec_obw_20M
            if obw > float(spec_obw):
                logger.info('OBW:                 ' + Fore.RED +
                            str(obw) + Style.RESET_ALL + 'MHz')
                result_obw = 'Fail'
            else:
                logger.info('OBW:                 ' + Fore.BLUE +
                            str(obw) + Style.RESET_ALL + 'MHz')
                result_obw = 'Pass'
        else:
            logger.error('Error: ' + str(data_obw[0]))
            obw = 'NA'
            spec_obw = 'NA'
            result_obw = 'NA'
        return obw, spec_obw, result_obw

    def get_flatness(self, mode):
        """
        get flatness
        :return:
        """
        if mode == '11b':
            flatness = 'NA'
            spec_flatness = 'NA'
            result_flatness = 'NA'
            pass
        else:
            data_flatness = self.instance.query(
                'WIFI;FETC:SEGM:OFDM:SFL:AVER:CHEC?')
            if data_flatness[0] == '0':
                flatness = data_flatness[0]
                spec_flatness = 0
                if int(flatness) == spec_flatness:
                    logger.info('Flatness:            ' +
                                Fore.BLUE + flatness + Style.RESET_ALL)
                    result_flatness = 'Pass'
                else:
                    logger.info('Flatness:            ' +
                                Fore.RED + flatness + Style.RESET_ALL)
                    result_flatness = 'Fail'
            else:
                logger.error('Error: ' + str(data_flatness[0]))
                flatness = 'NA'
                spec_flatness = 'NA'
                result_flatness = 'NA'
        return flatness, spec_flatness, result_flatness

    def get_ramp_time(self, mode):
        if mode == '11b':
            data_on_time = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:RAMP:ON:TRIS?')
            time.sleep(0.2)
            spec_ramp_on_time = 2.0
            if data_on_time[0] == 0.0:
                ramp_on_time = data_on_time[1]
                ramp_on_time = float(ramp_on_time) * 1000000
                ramp_on_time = self.__formats__(ramp_on_time)
                if float(ramp_on_time) > spec_ramp_on_time:
                    logger.info('Ramp On Time:        ' + Fore.RED +
                                ramp_on_time + Style.RESET_ALL + 'us')
                    result_ramp_on_time = 'Fail'
                else:
                    logger.info('Ramp On Time:        ' + Fore.BLUE +
                                ramp_on_time + Style.RESET_ALL + 'us')
                    result_ramp_on_time = 'Pass'
            else:
                logger.error('Error: ' + str(data_on_time[0]))
                ramp_on_time = 'NA'
                result_ramp_on_time = 'NA'
            data_off_time = self.instance.query_ascii_values(
                'WIFI;FETC:SEGM:RAMP:OFF:TRIS?')
            time.sleep(0.2)
            spec_ramp_off_time = 2.0
            if data_off_time[0] == 0.0:
                ramp_off_time = data_off_time[1]
                ramp_off_time = float(ramp_off_time) * 1000000
                ramp_off_time = self.__formats__(ramp_off_time)
                if float(ramp_off_time) > spec_ramp_off_time:
                    logger.info('Ramp Off Time:       ' + Fore.RED +
                                ramp_off_time + Style.RESET_ALL + 'us')
                    result_ramp_off_time = 'Fail'
                else:
                    logger.info('Ramp Off Time:       ' + Fore.BLUE +
                                ramp_off_time + Style.RESET_ALL + 'us')
                    result_ramp_off_time = 'Pass'
            else:
                logger.error('Error: ' + str(data_off_time[0]))
                ramp_off_time = 'NA'
                result_ramp_off_time = 'NA'
        else:
            ramp_on_time = result_ramp_on_time = ramp_off_time = result_ramp_off_time = 'NA'
        return ramp_on_time, result_ramp_on_time, ramp_off_time, result_ramp_off_time

    # for normal rx sensitivity test
    def vsg(self, mw, mode, bw, rates, channel, rlevel):
        # rint(mw, IQ_ROUT, IQ_PORT, IQ_ROUT)
        self.instance.write('%sROUT%s;PORT:RES RF%s,VSG%s' %
                            (mw, IQ_ROUT, IQ_PORT, IQ_ROUT))
        self.instance.write('CHAN1;WIFI')
        channels = int(channel) * 1000000
        self.instance.write('%sVSG%s;FREQ:cent %d' % (mw, IQ_ROUT, channels))
        if int(bw) > 160:
            sampling_rate = 320000000
        else:
            sampling_rate = 240000000
        self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
        # rlevel = start + loss
        logger.debug(rlevel)
        self.instance.write('%sVSG%s;POW:lev %d' % (mw, IQ_ROUT, rlevel))
        self.instance.write('VSG1;POW:STAT ON')
        self.instance.write('VSG1;MOD:STAT ON')
        self.instance.write('VSG1;WAVE:EXEC OFF')
        self.instance.write('VSG1;WLIS:COUN %d' % int(RX_PACKETS))
        # wave = 'OFDM-6'
        if mode == '11b' and rates == '1':
            wave = 'DSSS-1'
            vsg_delay = int(RX_PACKETS) / 100 + 5 - \
                int(rates) * int(RX_PACKETS) / 1000
        elif mode == '11b' and rates == '2':
            wave = 'DSSS-2L'
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1000
        elif mode == '11b' and rates == '5_5':
            rates = '5.5'
            wave = 'CCK-5_5S'
            vsg_delay = int(RX_PACKETS) / 100 - \
                int(float(rates) * int(RX_PACKETS) / 1000)
        elif mode == '11b' and rates == '11':
            wave = 'CCK-11S'
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1800
        elif mode == '11g' or mode == '11a':
            wave = 'OFDM-' + rates
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 6000
        elif mode == '11n':
            wave = 'HT' + bw + '_MCS' + rates
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1000
        elif mode == '11ac':
            wave = '11AC_VHT' + bw + '_S1_MCS' + rates
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1000
        elif mode == '11ax':
            wave = '11AX_HE' + bw + '_S1_MCS' + rates
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1200
        elif mode == '11be':
            wave = '11BE_EHT' + bw + '_S1_MCS' + rates
            vsg_delay = int(RX_PACKETS) / 100 - int(rates) * \
                int(RX_PACKETS) / 1200
        # logger.info(wave)
        logger.info('Delay Time:' + str(vsg_delay))
        self.instance.write('VSG1; WAVE:LOAD "/user/WiFi_%s.iqvsg"' % wave)
        self.instance.write('VSG1 ;wave:exec off')
        self.instance.write('WLIST:WSEG1:DATA "/user/WiFi_%s.iqvsg"' % wave)
        self.instance.write('wlist:wseg1:save')
        self.instance.write('WLIST:COUNT:ENABLE WSEG1')
        self.instance.write('WAVE:EXEC ON, WSEG1')
        time.sleep(vsg_delay)
        self.instance.write('VSG1 ;WAVE:EXEC OFF')
        self.instance.write('WLIST:COUNT:DISABLE WSEG1')

    # # for LDPC
    # def vsg(self, mw, mode, bw, rates, channel, rlevel):
    #     # rint(mw, IQ_ROUT, IQ_PORT, IQ_ROUT)
    #     self.instance.write('%sROUT%s;PORT:RES RF%s,VSG%s' % (mw, IQ_ROUT, IQ_PORT, IQ_ROUT))
    #     self.instance.write('CHAN1;WIFI')
    #     channels = int(channel) * 1000000
    #     self.instance.write('%sVSG%s;FREQ:cent %d' % (mw, IQ_ROUT, channels))
    #     if int(bw) > 80:
    #         sampling_rate = 240000000
    #     else:
    #         sampling_rate = 160000000
    #     self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
    #     # rlevel = start + loss
    #     logger.debug(rlevel)
    #     self.instance.write('%sVSG%s;POW:lev %d' % (mw, IQ_ROUT, rlevel))
    #     self.instance.write('VSG1;POW:STAT ON')
    #     self.instance.write('VSG1;MOD:STAT ON')
    #     self.instance.write('VSG1;WAVE:EXEC OFF')
    #     self.instance.write('VSG1;WLIS:COUN %d' % int(RX_PACKETS))
    #     # wave = 'OFDM-6'
    #     if mode == '11b' and rates == '1':
    #         wave = 'CCK_1_Fs160'
    #         vsg_delay = int(RX_PACKETS) / 100 + 5 - int(rates) * int(RX_PACKETS) / 1000
    #     elif mode == '11b' and rates == '2':
    #         wave = 'DSSS-2L'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 1000
    #     elif mode == '11b' and rates == '5.5':
    #         wave = 'CCK-5_5S'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(float(rates) * int(RX_PACKETS) / 1000)
    #     elif mode == '11b' and rates == '11':
    #         wave = 'CCK_11_Fs160'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 1800
    #     elif mode == '11g' or mode == '11a':
    #         wave = 'LEG' + rates + '_1500bytes_100us_Fs160'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 6000
    #     elif mode == '11n':
    #         wave = 'MCS' + rates + '_HT' + bw + '_BCC_MM_LGI_1000bytes_PG100us_Fs160'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 1000
    #     elif mode == '11ac':
    #         wave = 'MCS' + rates + '_NSS1_VHT' + bw + '_SGI_LDPC_MM_4000B_PG100us'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 1000
    #     elif mode == '11ax':
    #         if rates == '0':
    #             length = '1000'
    #         else:
    #             length = '4000'
    #         wave = 'HE' + rates + '_NSS1_HE' + bw + '_LDPC_' + length + 'b_PG100us_CPLTF1_PE2'
    #         vsg_delay = int(RX_PACKETS) / 100 - int(rates) * int(RX_PACKETS) / 1200
    #     # logger.info(wave)
    #     logger.info('Delay Time:' + str(vsg_delay))
    #     self.instance.write('VSG1; WAVE:LOAD "/user/%s.iqvsg"' % wave)
    #     self.instance.write('VSG1 ;wave:exec off')
    #     self.instance.write('WLIST:WSEG1:DATA "/user/%s.iqvsg"' % wave)
    #     self.instance.write('wlist:wseg1:save')
    #     self.instance.write('WLIST:COUNT:ENABLE WSEG1')
    #     self.instance.write('WAVE:EXEC ON, WSEG1')
    #     time.sleep(vsg_delay)
    #     self.instance.write('VSG1 ;WAVE:EXEC OFF')
    #     self.instance.write('WLIST:COUNT:DISABLE WSEG1')

    def vsg_aj(self, mw, mode, bw, rates, channel, rlevel):
        self.instance.write(
            '%sROUT%s;PORT:RES RF%s,VSG%s' % (mw, IQ_ROUT_INTERFERE, IQ_PORT_INTERFERE, IQ_ROUT_INTERFERE))
        self.instance.write('CHAN1;WIFI')
        if int(bw) == 20 and 2400 < int(channel) < 2440:
            channel_aj = int(channel) + 25
        elif int(bw) == 20 and 2440 < int(channel) < 2483.5:
            channel_aj = int(channel) - 25
        elif int(bw) == 40 and int(channel) == 2422:
            channel_aj = int(channel) + 50
        elif int(bw) == 40 and int(channel) == 2452:
            channel_aj = int(channel) - 50
        elif int(bw) == 20:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600 or 5745 <= int(channel) <= 5785:
                channel_aj = int(channel) + 20
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5785 < int(channel) <= 5825:
                channel_aj = int(channel) - 20
        elif int(bw) == 40:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600 or 5745 <= int(channel) <= 5785:
                channel_aj = int(channel) + 40
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5785 < int(channel) <= 5825:
                channel_aj = int(channel) - 40
        elif int(bw) == 80:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600:
                channel_aj = int(channel) + 80
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5745 < int(channel) <= 5825:
                channel_aj = int(channel) - 80
        elif int(bw) == 160:
            if 5100 < int(channel) < 5500:
                channel_aj = int(channel) + 160
            elif 5500 < int(channel) <= 5825:
                channel_aj = int(channel) - 160
        else:
            logger.info('Test Channel is not right! No adjacent channel!')
            return False
        channels = channel_aj * 1000000
        self.instance.write('%sVSG%s;FREQ:cent %d' % (mw, IQ_ROUT, channels))
        if int(bw) > 80:
            sampling_rate = 240000000
        else:
            sampling_rate = 160000000
        self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
        # rlevel = start + loss
        logger.debug(rlevel)
        self.instance.write('%sVSG%s;POW:lev %d' % (mw, IQ_ROUT, rlevel))
        # wave = 'OFDM-6'
        if mode == '11b' and rates == '1':
            wave = 'DSSS-1'
        elif mode == '11b' and rates == '2':
            wave = 'DSSS-2L'
        elif mode == '11b' and rates == '5.5':
            wave = 'CCK-5_5S'
        elif mode == '11b' and rates == '11':
            wave = 'CCK-11S'
        elif mode == '11g' or mode == '11a':
            wave = 'OFDM-' + rates
        elif mode == '11ng' or mode == '11na':
            wave = 'HT' + bw + '_MCS' + rates
        elif mode == '11ac':
            wave = '11AC_VHT' + bw + '_S1_MCS' + rates
        elif mode == '11ax':
            wave = '11AX_HE' + bw + '_S1_HE' + rates
        elif mode == '11be':
            wave = '11BE_EHT' + bw + '_S1_HE' + rates
        # logger.info(wave)
        self.instance.write('VSG1; WAVE:LOAD "/user/WiFi_%s.iqvsg"' % wave)
        self.instance.write('VSG1;WAVE:EXEC ON')
        self.instance.write('VSG1;POW:STAT ON')
        self.instance.write('VSG1;MOD:STAT ON')

    def vsg_naj(self, mw, mode, bw, rates, channel, rlevel):
        self.instance.write(
            '%sROUT%s;PORT:RES RF%s,VSG%s' % (mw, IQ_ROUT_INTERFERE, IQ_PORT_INTERFERE, IQ_ROUT_INTERFERE))
        self.instance.write('CHAN1;WIFI')
        if int(bw) == 20 and 2400 < int(channel) <= 2422:
            channel_naj = int(channel) + 50
        elif int(bw) == 20 and 2462 <= int(channel) < 2483.5:
            channel_naj = int(channel) - 50
        elif int(bw) == 20:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600 or 5745 <= int(channel) <= 5785:
                channel_naj = int(channel) + 40
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5785 < int(channel) <= 5825:
                channel_naj = int(channel) - 40
        elif int(bw) == 40:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600 or 5745 <= int(channel) <= 5785:
                channel_naj = int(channel) + 80
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5785 < int(channel) <= 5825:
                channel_naj = int(channel) - 80
        elif int(bw) == 80:
            if 5100 < int(channel) < 5250 or 5500 <= int(channel) <= 5600:
                channel_naj = int(channel) + 160
            elif 5250 < int(channel) <= 5320 or 5600 < int(channel) < 5745 or 5745 < int(channel) <= 5825:
                channel_naj = int(channel) - 160
        elif int(bw) == 160:
            if 5100 < int(channel) < 5500:
                channel_naj = int(channel) + 320
            elif 5500 < int(channel) <= 5825:
                channel_naj = int(channel) - 320
        else:
            logger.info('Test Channel is not right! No adjacent channel!')
            return False
        channels = channel_naj * 1000000
        self.instance.write('%sVSG%s;FREQ:cent %d' % (mw, IQ_ROUT, channels))
        if int(bw) > 80:
            sampling_rate = 240000000
        else:
            sampling_rate = 160000000
        self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
        # rlevel = start + loss
        logger.debug(rlevel)
        self.instance.write('%sVSG%s;POW:lev %d' % (mw, IQ_ROUT, rlevel))
        # wave = 'OFDM-6'
        if mode == '11b' and rates == '1':
            wave = 'DSSS-1'
        elif mode == '11b' and rates == '2':
            wave = 'DSSS-2L'
        elif mode == '11b' and rates == '5.5':
            wave = 'CCK-5_5S'
        elif mode == '11b' and rates == '11':
            wave = 'CCK-11S'
        elif mode == '11g' or mode == '11a':
            wave = 'OFDM-' + rates
        elif mode == '11ng' or mode == '11na':
            wave = 'HT' + bw + '_MCS' + rates
        elif mode == '11ac':
            wave = '11AC_VHT' + bw + '_S1_MCS' + rates
        elif mode == '11ax':
            wave = '11AX_HE' + bw + '_S1_HE' + rates
        elif mode == '11be':
            wave = '11BE_EHT' + bw + '_S1_HE' + rates
        # logger.info(wave)
        self.instance.write('VSG1; WAVE:LOAD "/user/WiFi_%s.iqvsg"' % wave)
        self.instance.write('VSG1;WAVE:EXEC ON')
        self.instance.write('VSG1;POW:STAT ON')
        self.instance.write('VSG1;MOD:STAT ON')

    def vsg_off(self):
        self.instance.write('VSG1 ;WAVE:EXEC OFF')

    def mimo_port(self):
        # reset port
        self.instance.write('SYS;MROUT:DEL;SYS;MVSA:DEL;SYS;MVSG:DEL')
        # reset settings
        self.instance.write('WiFi;MRST')
        # 2x2 mimo for 80M(JUST FOR IQXEL160)
        self.instance.write(
            'MVSA:DEF:ADD VSA1;MVSA:DEF:ADD VSA12;MROUT:DEF:ADD ROUT1;MROUT:DEF:ADD ROUT12')
        self.instance.write(
            'MROUT1;PORT:RES RF1,VSA11;MROUT2;PORT:RES RF2,VSA12')
        # other
        self.instance.write('AMOD?')

    def vsa_mimo(self, mode, bw, rates, channel, target_power):
        self.instance.write('CHAN1;WIFI')
        self.instance.write('MVSAAL;TRIG:SOUR VIDeo')
        logger.debug(channel)
        channels = int(channel) * 1000000
        logger.debug(channels)
        self.instance.write('MVSAAL;FREQ:cent %s' % str(channels))
        if RL == '1':
            self.instance.write('MVSAAL;RLEVel:AUTO' % IQ_ROUT)
        else:
            rlevel = target_power + 12
            logger.debug(str(rlevel))
            self.instance.write('MVSAAL;RLEV %d;*wai;*opc?' % rlevel)
        if int(bw) > 80:
            sampling_rate = 240000000
        else:
            sampling_rate = 160000000
        self.instance.write('MVSAAL;SRAT %d' % sampling_rate)
        if mode == '11n':
            capture_time = (12 - float(rates) * 10 / 7) / 1000
            standard = 'OFDM'
            mask_limit = 'AUTO'
        elif mode == '11ac':
            capture_time = (8 - float(rates) * 2 / 3) / 1000
            standard = 'OFDM'
            mask_limit = 'AUTO'
        elif mode == '11ax':
            capture_time = (9 - float(rates) * 2 / 3) / 1000
            standard = 'OFDM'
            mask_limit = '11AX'
        elif mode == '11be':
            capture_time = (9 - float(rates) * 2 / 3) / 1000
            standard = 'OFDM'
            mask_limit = '11BE'
        else:
            capture_time = 10
            standard = 'OFDM'
            mask_limit = 'AUTO'
        if mode == '11n' and EVM_N == '1':
            channel_estimation = 'DATA'
        elif mode == '11ac' and EVM_AC == '1':
            channel_estimation = 'DATA'
        elif mode == '11ax' and EVM_AX == '1':
            channel_estimation = 'DATA'
        elif mode == '11be' and EVM_BE == '1':
            channel_estimation = 'DATA'
        else:
            channel_estimation = 'LTF'
        logger.debug('Captime: ' + str(capture_time))
        self.instance.write('CHAN1;WIFI;CONF:STAN %s' % standard)
        self.instance.write('CHAN1;WIFI;CONF:OFDM:CEST %s' %
                            channel_estimation)
        self.instance.write('CHAN1;WIFI;CONF:SPEC:HLIM:TYPE %s' % mask_limit)
        self.instance.write('MVSAALL;CAPT:TIME %s' % capture_time)

    def analysis_mimo(self):
        """
        let iq get the data and analysis
        :return:
        """
        logger.debug('MIMO')
        self.instance.write('CHAN1')
        self.instance.write(
            'MVSAALL ;MVSGALL:INST:COUN 1;MVSAALL:INST:COUN 1;init')
        self.instance.write('WIFI')
        status_pwr = self.instance.write('calc:pow 0, 2;*wai;*opc?')
        time.sleep(1)
        status_txq = self.instance.write('calc:txq 0, 2;*wai;*opc?')
        time.sleep(1)
        status_ccdf = self.instance.write('calc:ccdf 0, 2;*wai;*opc?')
        status_ramp = self.instance.write('calc:ramp 0, 2;*wai;*opc?')
        status_spec = self.instance.write('calc:spec 0, 2;*wai;*opc?')
        status = 0
        while status_pwr != '1' or status_txq != '1' or status_spec != '1' or status_ramp != '1' or status_ccdf != '1':
            status_pwr = self.instance.write('calc:pow 0, 2;*wai;*opc?')
            time.sleep(1)
            status_txq = self.instance.write('calc:txq 0, 2;*wai;*opc?')
            time.sleep(1)
            status_ccdf = self.instance.write('calc:ccdf 0, 2;*wai;*opc?')
            status_ramp = self.instance.write('calc:ramp 0, 2;*wai;*opc?')
            status_spec = self.instance.write('calc:spec 0, 2;*wai;*opc?')
            logger.debug(status_pwr)
            status += 1
            if status > 2:
                logger.error('No capture data for segment!')
                break


class DUT:
    def __init__(self):
        self.ssh = paramiko.SSHClient()
        # self.ssh.load_host_keys()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            self.ssh.connect(hostname=DUT_IP, port=DUT_SSH_PORT,
                             username=DUT_USERNAME, password=DUT_PASSWORD)
        except:
            print('...Connnection fail...')
        else:
            logger.info('...Connection suceess...')
            stdin, stdout, stderr = self.ssh.exec_command('df')
            result = stdout.read().decode('utf-8')
            logger.debug(result)
            if DUT_USERNAME != 'root':
                logger.debug('No root user login...')
                self.chan = self.ssh.invoke_shell()
                time.sleep(0.1)
                self.chan.send('su - \n')
                buff = ''
                while not buff.endswith('Password: '):
                    resp = self.chan.recv(9999).decode('utf-8')
                    buff += str(resp)
                    logger.debug(buff)
                self.chan.send(EXT1)
                self.chan.send('\n')
                buff = ''
                while not buff.endswith('# '):
                    resp = self.chan.recv(9999).decode('utf-8')
                    buff += str(resp)
                    logger.debug(buff)
                self.chan.send(EXT2)
                self.chan.send('\n')
                buff = ''
                while not buff.endswith('# '):
                    resp = self.chan.recv(9999).decode('utf-8')
                    buff += str(resp)
                    logger.debug(buff)
            else:
                logger.debug('Root user login...')
                logger.debug(EXT2)
                # stdin, stdout, stderr = self.ssh.exec_command(EXT2+'\r\n')
                # result = stdout.read().decode('utf-8')
                # err = stderr.read().decode('utf-8')
                # logger.debug(result)
                # logger.error(err)
                stdin, stdout, stderr = self.ssh.exec_command('df')
                result = stdout.read().decode('utf-8')
                err = stderr.read().decode('utf-8')
                logger.debug(result)
                logger.error(err)
            time.sleep(5)

    def close(self):
        if self.ssh is not None:
            self.ssh.close()
            self.ssh = None
    
    def __command__(self, cmd):
        logger.info(cmd)
        if DUT_USERNAME != 'root':
            self.chan.send(cmd)
            self.chan.send('\r\n')
            buff = ''
            while not buff.endswith('# '):
                resp = self.chan.recv(9999).decode('utf-8')
                buff += str(resp)
                # logger.debug(buff)
                time.sleep(0.1)
            logger.info(buff)
            return buff
        else:
            stdin, stdout, stderr = self.ssh.exec_command(cmd)
            result = stdout.read().decode('utf-8')
            err = stderr.read().decode('utf-8')
            # 等待指令执行完成并获取返回码
            exit_status = stdin.channel.recv_exit_status()
            # 检查返回码是否为0（0通常表示成功）
            if exit_status == 0:
                logger.debug("Command executed successfully.")
                logger.debug(result)
            else:
                logger.debug(f"Command failed with exit status {exit_status}.")
                logger.error(err)
            return result

    def debug_log(self):
        if LOG_ENABLE == '1':
            self.__command__('iwpriv ra0 set Debug=1:6')
            # self.__command__('iwpriv rai0 set Debug=3')
            # self.__command__('iwpriv rax0 set Debug=5')
        else:
            self.__command__('iwpriv ra0 set Debug=0')

    def reset_cali(self):
        if CALI_2G == '1':
            self.__command__('iwpriv phy0 e2p 0=0\r\n')
        elif CALI_5G == '1':
            self.__command__('iwpriv phy1 e2p 0=0\r\n')
        elif CALI_6G == '1':
            self.__command__('iwpriv phy2 e2p 0=0\r\n')

    def ate_start(self):
        # if int(channel) < 5000:
        #     band = ID_2G
        #     # phyid = PHYID_2G
        # elif int(channel) < 5500:
        #     band = ID_5G_LOW
        #     # phyid = PHYID_5G_LOW
        # elif int(channel) >= 5500 and int(channel) < 5925:
        #     band = ID_5G_HIGH
        #     # phyid = PHYID_5G_HIGH
        # elif int(channel) >= 5925 and int(channel) < 6520:
        #     band = ID_6G_LOW
        #     # phyid = PHYID_6G_LOW
        # elif int(channel) >= 6520:
        #     band = ID_6G_HIGH
            # phyid = PHYID_6G_HIGH
        # self.__command__(f'ated')
        self.__command__(f'iwpriv {ID_5G_LOW} set ATE=ATESTART')

    def tx_ppm(self, channel, mode, rate, bw, chain):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
            e2p_addr = 'BA1'
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
            e2p_addr = '1269'
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
            e2p_addr = '1269'
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
            e2p_addr = '1269'
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_LOW
            e2p_addr = '1269'
        # for TX
        # self.__command__(f'iwpriv {band} set ATE=TXSTART')
        # self.__command__(f'iwpriv {band} set fw_dbg=1:78')
        # self.__command__(f'iwpriv {band} set fwlog=0:0')
        self.__command__(f'iwpriv {band} set ATE=TXSTOP')
        # self.__command__(f'iwpriv {band} set ATE=TXREVERT')
        time.sleep(3)
        self.__command__(f'iwpriv {band} set ATEDA=00:11:22:33:44:55')
        self.__command__(f'iwpriv {band} set ATESA=00:aa:bb:cc:dd:ee')
        self.__command__(f'iwpriv {band} set ATEBSSID=00:11:22:33:44:55')
        # logger.debug(mode+rate+bw+chain)
        # logger.debug(type(rate))
        # logger.debug(rate_11ag)
        # logger.debug(type(rate_11ag[7]))
        rate = int(rate)
        if mode == '11b' and float(rate) in rate_11b:
            for value, item in enumerate(rate_11b):
                if rate == item:
                    rates = value
                    modes = 0
        elif int(rate) in rate_11ag:
            for value, item in enumerate(rate_11ag):
                if rate == item:
                    rates = value
                    modes = 1
        elif mode == '11n':
            rates = int(rate)
            modes = 3
        elif mode == '11ac':
            rates = int(rate)
            modes = 4
        elif mode == '11ax':
            rates = int(rate)
            modes = 8
        elif mode == '11be':
            rates = int(rate)
            modes = 13
        logger.debug(rates+modes)
        self.__command__(f'iwpriv {band} set ATETXMODE={modes}')
        self.__command__(f'iwpriv {band} set ATEIPG=0')
        self.__command__(f'iwpriv {band} set ATETXMCS={rates}')
        self.__command__(f'iwpriv {band} set ATETXBW=0')
        self.__command__(f'iwpriv {band} set ATETXGI=1')
        default_offset = self.__command__(f'iwpriv {phyid} e2p {e2p_addr}')
        logger.debug(default_offset)
        default_offset = re.findall(':0x(.+)', default_offset)[0].strip()[-2:]
        logger.debug(default_offset)
        default_offset = bin(int(default_offset, 16))[-7:]
        logger.debug(default_offset)
        default_offset = int(default_offset,2)
        self.__command__(f'iwpriv {band} set ATETXFREQOFFSET={default_offset}')
        if mode == '11ax' and int(bw) >= 40:
            self.__command__(f'iwpriv {band} set ATETXLDPC=1')
        self.__command__(f'iwpriv {band} set ATETXLEN=1024')
        if chain == '0':
            chains = '1'
        elif chain == '1':
            chains = '2'
        elif chain == '2':
            chains = '4'
        elif chain == '3':
            chains = '8'
        elif chain == '4':
            chains = '16'
        self.__command__(f'iwpriv {band} set ATETXANT={chains}')
        self.__command__(f'iwpriv {band} set ATERXANT={chains}')
        self.__command__(f'iwpriv {band} set ATETXCNT=0')
        if int(channel) < 5000:
            channels = '{:.0f}'.format((int(channel) - 2407) / 5)
            channels = str(channels)
        elif int(channel) > 5000 and int(channel) < 5850:
            channels = '{:.0f}'.format((int(channel) - 5000) / 5)
            channels = str(channels)
        elif int(channel) > 5900:
            channels = '{:.0f}'.format((int(channel) - 5950) / 5)
            channels = str(channels)
        logger.debug(channel)
        # ATECHANNEL must be executed before TXPOW
        self.__command__(f'iwpriv {band} set ATECHANNEL={channels}')
        self.__command__(f'iwpriv {band} set ATE=TXCOMMIT')
        self.__command__(f'iwpriv {band} set ATE=TXFRAME')
        logger.info('TX COMMANDS DONE')
        return default_offset

    def adjust_ppm(self, channel, ppm):
        """
        adjust ppm to 0
        :param ppm:
        :return:
        """
        if int(channel) < 5000:
            band = ID_2G
            # phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            # phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            # phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            # phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            # phyid = PHYID_6G_HIGH
        self.__command__(f'iwpriv {band} set ATETXFREQOFFSET={ppm}')

        # default_offset = self.__command__(f'iwpriv {band} e2p 77')
        # logger.debug(default_offset)
        # default_offset = re.findall(':0x(.+)', default_offset)[0].strip()[-2:]
        # logger.debug(default_offset)
        # default_offset = bin(int(default_offset, 16))[-7:]
        # logger.debug(default_offset)
        # default_offset = int(default_offset,2)
        # adjust_ppm = hex(int(default_offset) + int(ppm))
        # logger.debug(adjust_ppm)
        # adjust_ppm = adjust_ppm[-2:]
        # logger.debug(adjust_ppm)
        # self.__command__(f'iwpriv {band} set e2p 77={adjust_ppm}')
        # xtal_comp = self.__command__(f'iwpriv {band} e2p 78')
        # self.__command__(f'iwpriv {band} set e2p 78=0')
    
    def write_ppm(self, channel, new_ppm_setting, default_ppm_setting):
        if int(channel) < 5000:
            # band = ID_2G
            phyid = PHYID_2G
            e2p_addr = 'BA5'
        elif int(channel) < 5500:
            # band = ID_5G_LOW
            phyid = PHYID_5G_LOW
            e2p_addr = '126F'
        elif int(channel) >= 5500 and int(channel) < 5925:
            # band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
            e2p_addr = '126F'
        elif int(channel) >= 5925 and int(channel) < 6520:
            # band = ID_6G_LOW
            phyid = PHYID_6G_LOW
            e2p_addr = '126F'
        elif int(channel) >= 6520:
            # band = ID_6G_LOW
            phyid = PHYID_6G_HIGH
            e2p_addr = '126F'
        delta = new_ppm_setting - default_ppm_setting
        if int(delta) >= 0:
            contr_bit = '1'
        else:
            contr_bit = '0'
        offset = bin(int(delta))[-6:]
        offset = re.findall('b(.+)', str(offset))[0]
        off_l = len(offset)
        add_s = 5 - off_l
        s = '0'
        for i in range(add_s):
            s += '0'
        offset_new = '1' + contr_bit + s + str(offset)
        offset_new = hex(int(offset_new,2))
        offset_new = re.sub('0x','',offset_new)
        self.__command__(f'iwpriv {phyid} e2p {e2p_addr}={offset_new}')

    def e2p(self, channel, address, value):
        if int(channel) < 5000:
            # band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            # band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            # band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            # band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            # band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        default_offset = self.__command__(f'iwpriv {phyid} e2p {address}')
        logger.debug(default_offset)
        default_offset = re.findall(':0x(.+)', default_offset)[0].strip()[:2]
        self.__command__(f'iwpriv {phyid} e2p {address}={default_offset}{value}')

    def bin_sync(self,channel):
        if int(channel) < 5000:
            band = ID_2G
            # phyid = PHYID_2G
            channel_s = 8
        elif int(channel) < 5500:
            band = ID_5G_LOW
            # phyid = PHYID_5G_LOW
            channel_s = 44
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            # phyid = PHYID_5G_HIGH
            channel_s = 138
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            # phyid = PHYID_6G_LOW
            channel_s = 37
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            # phyid = PHYID_6G_HIGH
            channel_s = 197
        # self.__command__(f'iwpriv {band} set bufferWriteBack=4')
        # time.sleep(5)
        # only for flash
        self.__command__(f'ated -i {band} -c "sync eeprom all"')
        time.sleep(10)
        self.__command__(f'iwpriv {band} set bufferMode=2')
        time.sleep(5)
        # switch channel
        self.__command__(f'iwpriv {band} set ATECHANNEL={channel_s}')
        

    def cali_save(self, channel):
        if int(channel) < 5000:
            band = ID_2G
            # phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            # phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            # phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            # phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            # phyid = PHYID_6G_HIGH
        self.__command__('pcd.sh stop')
        time.sleep(6)
        self.__command__('rm /swr/configs_backup/factory/e2p*')
        self.__command__('rm /swr/backup/factory/e2p*')
        self.__command__('rm /configs/factory/e2p*')
        self.__command__('rm /mnt/vendor/nvcfg/e2p.md5')
        self.__command__(f'iwpriv {band} set bufferWriteBack=4')
        time.sleep(3)
        result = self.__command__('md5sum /mnt/vendor/nvcfg/e2p')
        result = re.findall('(\w+) ', str(result))[0]
        path = os.getcwd()
        # print(path)
        os.popen(f'echo {result} >{path}\e2p.md5')
        os.popen(f'adb push {path}\e2p.md5 /mnt/vendor/nvcfg\n')
        self.__command__('cp /mnt/vendor/nvcfg/e2p* /configs/factory/')
        self.__command__('sync')

    def tx(self, channel, mode, rate, bw, chain):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        # for TX
        self.__command__(f'iwpriv {band} set fw_dbg=1:78')
        self.__command__(f'iwpriv {band} set fwlog=0:0')
        # self.__command__(f'iwpriv {band} set ATECTRLBANDIDX={phyid}')
        # self.__command__(f'iwpriv {band} set ATECTRLBANDIDX=0')
        # self.__command__(f'iwpriv {band} set ATE=ATESTOP')
        # self.__command__(f'iwpriv {band} set ATE=TXSTART')
        self.__command__(f'iwpriv {band} set ATE=TXSTOP')
        self.__command__(f'iwpriv {band} set ATE=TXREVERT')
        time.sleep(3)
        self.__command__(f'iwpriv {band} set ATEDA=00:11:22:33:44:55')
        self.__command__(f'iwpriv {band} set ATESA=00:aa:bb:cc:dd:ee')
        self.__command__(f'iwpriv {band} set ATEBSSID=00:11:22:33:44:55')

        # logger.debug(mode+rate+bw+chain)
        # logger.debug(type(rate))
        # logger.debug(rate_11ag)
        # logger.debug(type(rate_11ag[7]))
        # rate = int(rate)
        if rate == '5_5':
            rates = '5.5'
        if mode == '11b' and float(rate) in rate_11b:
            for value, item in enumerate(rate_11b):
                if float(rate) == item:
                    rates = value
                    modes = 0
        elif mode == '11g' and int(rate) in rate_11ag:
            for value, item in enumerate(rate_11ag):
                if int(rate) == item:
                    rates = value
                    modes = 1
                    gi = 0
        elif mode == '11a' and int(rate) in rate_11ag:
            for value, item in enumerate(rate_11ag):
                if int(rate) == item:
                    rates = value
                    modes = 1
                    gi = 0
        # elif mode == '11n':
        #     rates = int(rate)
        #     modes = 2
        elif mode == '11n' and int(rate) in rate_11n:
            for value, item in enumerate(rate_11n):
                if int(rate) == item:
                    rates = value
                    modes = 2
                    gi = 1
        # elif mode == '11ac':
        #     rates = int(rate)
        #     modes = 4
        elif mode == '11ac' and int(rate) in rate_11ac:
            for value, item in enumerate(rate_11ac):
                if int(rate) == item:
                    rates = value
                    modes = 4
                    gi = 1
        # elif mode == '11ax':
        #     rates = int(rate)
        #     modes = 8
        elif mode == '11ax' and int(rate) in rate_11ax:
            for value, item in enumerate(rate_11ax):
                if int(rate) == item:
                    rates = value
                    modes = 8
                    gi = 2
        elif mode == '11be' and int(rate) in rate_11be:
            for value, item in enumerate(rate_11be):
                if int(rate) == item:
                    rates = value
                    modes = 13
                    gi = 2
        logger.debug(rates+modes)
        self.__command__(f'iwpriv {band} set ATETXMODE={modes}')
        self.__command__(f'iwpriv {band} set ATEIPG=50')
        self.__command__(f'iwpriv {band} set ATETXMCS={rates}')
        if bw == '20':
            bws = '0'
            txlen = '1024'
        elif bw == '40':
            bws = '1'
            txlen = '2048'
        elif bw == '80':
            bws = '2'
            txlen = '4096'
        elif bw == '160':
            bws = '5'
            txlen = '8192'
        elif bw == '320':
            bws = '12'
            txlen = '16000'
        self.__command__(f'iwpriv {band} set ATETXBW={bws}')
        self.__command__(f'iwpriv {band} set ATETXGI={gi}')
        if int(bw) >= 40:
            if mode == '11ax' or mode == '11be':
                self.__command__(f'iwpriv {band} set ATETXLDPC=1')
        self.__command__(f'iwpriv {band} set ATETXLEN={txlen}')
        if chain == '0':
            chains = '1'
        elif chain == '1':
            chains = '2'
        elif chain == '2':
            chains = '4'
        elif chain == '3':
            chains = '8'
        elif chain == '4':
            chains = '16'
        self.__command__(f'iwpriv {band} set ATETXANT={chains}')
        self.__command__(f'iwpriv {band} set ATERXANT={chains}')
        self.__command__(f'iwpriv {band} set ATETXCNT=100000')
        # self.__command__(f'iwpriv {band} set ATETXFREQOFFSET=42')
        if int(channel) < 5000:
            channels = '{:.0f}'.format((int(channel) - 2407) / 5)
            channels = str(channels)
        elif int(channel) > 5000 and int(channel) < 5850:
            channels = '{:.0f}'.format((int(channel) - 5000) / 5)
            channels = str(channels)
        elif int(channel) > 5900:
            channels = '{:.0f}'.format((int(channel) - 5950) / 5)
            channels = str(channels)
        logger.debug(channels)
        # ATECHANNEL must be executed before TXPOW
        self.__command__(f'iwpriv {band} set ATECHANNEL={channels}')
        # default tx power
        self.__command__(f'iwpriv {band} set ATETXPOW=127')
        self.__command__(f'iwpriv {band} set ATE=TXCOMMIT')
        self.__command__(f'iwpriv {band} set ATE=TXFRAME')
        logger.info('TX COMMANDS DONE')

    def tx_off(self, channel):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        self.__command__(f'iwpriv {band} set ATE=TXSTOP')
        # self.__command__(f'iwpriv {band} set ATE=ATESTOP')

    def adjust_power(self, channel, chain, gain):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        self.__command__(f'iwpriv {band} set ATECHOFFSET={chain}:{gain}')
        # 0~63,unit is 0.5dB, POWERCTRL=1 to make separately configureable
        # self.__command__(f'iwpriv {band} set ATETXPOWERCTRL=1')
        # self.__command__(f'iwpriv {band} set ATETXPOWE1=15')
        # self.__command__(f'iwpriv {band} set ATETXPOWERCTRL=1')
        # self.__command__(f'iwpriv {band} set ATETXPOWE2=15')
        # self.__command__(f'iwpriv {band} set ATETXPOWERCTRL=1')
        # self.__command__(f'iwpriv {band} set ATETXPOWE3=15')
    
    def adjust_power_ch(self, channel, chain, gain):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        if gain > 0:
            tag = 192
        elif gain <= 0:
            tag = 128
        gain = tag + abs(gain)
        gain = hex(int(gain))[2:]
        self.__command__(f'iwpriv {band} set ATECHOFFSET={chain}:{gain}')

    def rx(self,channel, mode, rate, bw, chain):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        # self.__command__(f'iwpriv {band} set ATECTRLBANDIDX={phyid}')
        self.__command__(f'iwpriv {band} set ATE=RXSTOP')
        # self.__command__(f'iwpriv {band} set ATE=ATESTART')
        time.sleep(3)
        self.__command__(f'iwpriv {band} set ResetCounter=0')
        # self.__command__(f'iwpriv {band} set ResetCounter=0')
        # self.__command__(f'iwpriv {band} set ATETXFREQOFFSET=42')
        if rate == '5_5':
            rates = '5.5'
        if mode == '11b' and float(rate) in rate_11b:
            for value, item in enumerate(rate_11b):
                if float(rate) == item:
                    rates = value
                    modes = 0
        elif mode == '11g' and int(rate) in rate_11ag:
            for value, item in enumerate(rate_11ag):
                if int(rate) == item:
                    rates = value
                    modes = 1
        elif mode == '11a' and int(rate) in rate_11ag:
            for value, item in enumerate(rate_11ag):
                if int(rate) == item:
                    rates = value
                    modes = 1
        # elif mode == '11n':
        #     rates = int(rate)
        #     modes = 2
        elif mode == '11n' and int(rate) in rate_11n:
            for value, item in enumerate(rate_11n):
                if int(rate) == item:
                    rates = value
                    modes = 2
        # elif mode == '11ac':
        #     rates = int(rate)
        #     modes = 4
        elif mode == '11ac' and int(rate) in rate_11ac:
            for value, item in enumerate(rate_11ac):
                if int(rate) == item:
                    rates = value
                    modes = 4
        # elif mode == '11ax':
        #     rates = int(rate)
        #     modes = 8
        elif mode == '11ax' and int(rate) in rate_11ax:
            for value, item in enumerate(rate_11ax):
                if int(rate) == item:
                    rates = value
                    modes = 8
        elif mode == '11be' and int(rate) in rate_11be:
            for value, item in enumerate(rate_11be):
                if int(rate) == item:
                    rates = value
                    modes = 13
        self.__command__(f'iwpriv {band} set ATETXMODE={modes}')
        self.__command__(f'iwpriv {band} set ATETXMCS={rates}')
        if bw == '40':
            bws = '1:1'
            # logger.info(channel)
        elif bw == '20':
            bws = '0'
        elif bw == '80':
            bws = '2:2'
        elif bw == '160':
            bws = '5'
        elif bw == '320':
            bws = '12'
        self.__command__(f'iwpriv {band} set ATETXBW={bws}')
        if chain == '0':
            chains = '1'
        elif chain == '1':
            chains = '2'
        elif chain == '2':
            chains = '4'
        elif chain == '3':
            chains = '8'
        elif chain == '4':
            chains = '16'
        self.__command__(f'iwpriv {band} set ATETXANT={chains}')
        self.__command__(f'iwpriv {band} set ATERXANT={chains}')
        logger.debug(rate)
        if int(channel) < 5000:
            channels = '{:.0f}'.format((int(channel) - 2407) / 5)
            channels = str(channels)
        elif int(channel) > 5000 and int(channel) < 5850:
            channels = '{:.0f}'.format((int(channel) - 5000) / 5)
            channels = str(channels)
        elif int(channel) > 5900:
            channels = '{:.0f}'.format((int(channel) - 5950) / 5)
            channels = str(channels)
        channels = str(channels)
        logger.debug(channel)
        self.__command__(f'iwpriv {band} set ATECHANNEL={channels}')
        self.__command__(f'iwpriv {band} set ATE=RXFRAME')
        logger.info('RX COMMANDS DONE')

    def get_statistics(self):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        result = self.__command__(f'iwpriv {band} show ATERXSTAT=stdout')
        # logger.debug(result)
        result = re.findall('all_mac_rx_ok_cnt : (\w+)', str(result))[0]
        logger.debug(result)
        rx_success = result
        logger.debug(rx_success)
        PER_value = float(int(RX_PACKETS) - int(rx_success)) / float(RX_PACKETS)
        logger.info('Packets: ' + str(RX_PACKETS) + ' PER: ' + str(PER_value))
        # self.sn.read_until(b'#', timeout=1)
        self.__command__(f'iwpriv {band} set ATERXSTATRESET=0;dmesg -c')
        # self.sn.read_until(b'#', timeout=1)
        # self.__command__(b'iwpriv %s set ResetCounter=0' % band.encode('ascii') + b'\n')
        return PER_value

    def rx_off(self):
        if int(channel) < 5000:
            band = ID_2G
            phyid = PHYID_2G
        elif int(channel) < 5500:
            band = ID_5G_LOW
            phyid = PHYID_5G_LOW
        elif int(channel) >= 5500 and int(channel) < 5925:
            band = ID_5G_HIGH
            phyid = PHYID_5G_HIGH
        elif int(channel) >= 5925 and int(channel) < 6520:
            band = ID_6G_LOW
            phyid = PHYID_6G_LOW
        elif int(channel) >= 6520:
            band = ID_6G_HIGH
            phyid = PHYID_6G_HIGH
        self.__command__(f'iwpriv {band} set ATE=RXSTOP')

    # def tssi_on_detector(self):
    #     if int(channel) < 5000:
    #         band = ID_2G
    #         phyid = PHYID_2G
    #     elif int(channel) < 5500:
    #         band = ID_5G_LOW
    #         phyid = PHYID_5G_LOW
    #     elif int(channel) >= 5500 and int(channel) < 5925:
    #         band = ID_5G_HIGH
    #         phyid = PHYID_5G_HIGH
    #     elif int(channel) >= 5925 and int(channel) < 6520:
    #         band = ID_6G_LOW
    #         phyid = PHYID_6G_LOW
    #     elif int(channel) >= 6520:
    #         band = ID_6G_HIGH
    #         phyid = PHYID_6G_HIGH
    #     self.__command__(f'iwpriv {band} e2p 9AE=0')

    # def tssi_on_conf(self):
    #     if int(channel) < 5000:
    #         band = ID_2G
    #         phyid = PHYID_2G
    #     elif int(channel) < 5500:
    #         band = ID_5G_LOW
    #         phyid = PHYID_5G_LOW
    #     elif int(channel) >= 5500 and int(channel) < 5925:
    #         band = ID_5G_HIGH
    #         phyid = PHYID_5G_HIGH
    #     elif int(channel) >= 5925 and int(channel) < 6520:
    #         band = ID_6G_LOW
    #         phyid = PHYID_6G_LOW
    #     elif int(channel) >= 6520:
    #         band = ID_6G_HIGH
    #         phyid = PHYID_6G_HIGH
    #     self.__command__(f'iwpriv {band} e2p 197=15')
    #     self.__command__(f'iwpriv {band} e2p 198=0D')
    
    # def tssi_on_disComp(self):
    #     if int(channel) < 5000:
    #         band = ID_2G
    #         phyid = PHYID_2G
    #     elif int(channel) < 5500:
    #         band = ID_5G_LOW
    #         phyid = PHYID_5G_LOW
    #     elif int(channel) >= 5500 and int(channel) < 5925:
    #         band = ID_5G_HIGH
    #         phyid = PHYID_5G_HIGH
    #     elif int(channel) >= 5925 and int(channel) < 6520:
    #         band = ID_6G_LOW
    #         phyid = PHYID_6G_LOW
    #     elif int(channel) >= 6520:
    #         band = ID_6G_HIGH
    #         phyid = PHYID_6G_HIGH
    #     for i in range(3):
    #         self.__command__(f'iwpriv {band} mac 830{i}C010=1')

    # def tssi_on_offset2zero(self):
    #     offset_addr_list = ['440','441','442','443','446','447','448','449','44C','44D','44E','44F','452','453','454','455',
    #     '458','459','45A','45B','45E','45F','460','461','464','465','466','467','46A','46B','46C','46D','A1C','A1D','A1E',
    #     'A1F','A22','A23','A24','A25','A28','A29','A2A','A2B','A2E','A2F','A30','A31','A34','A35','A36','A37','A3A','A3B',
    #     'A3C','A3D','A40','A41','A42','A43','A46','A47','A48','A49']
    #     for addr in offset_addr_list:
    #         self.__command__(f'iwpriv {band} e2p {addr}=0')
    #         addr_1 = hex(int(addr, 16) + 48)[-3:]
    #         self.__command__(f'iwpriv {band} e2p {addr_1}=0')
    #         addr_2 = hex(int(addr_1, 16) + 48)[-3:]
    #         self.__command__(f'iwpriv {band} e2p {addr_2}=0')
    #         addr_3 = hex(int(addr_2, 16) + 48)[-3:]
    #         self.__command__(f'iwpriv {band} e2p {addr_3}=0')

    # def tssi_on_readdBv(self, chain):
    #     dbv = self.__command__(f'iwpriv {band} mac 830{chain}C770')
    #     #ROOT:rai0      mac:[0x8303c770]:01250129
    #     logger.debug(dbv)
    #     dbv = re.search(']:(\w+)', dbv)[0][-3:]
    #     logger.debug(dbv)
    #     if int(dbv,16) > 2048:
    #         v = int(dbv,16) - 4096
    #     else:
    #         v = int(dbv,16)/32
    #     return dbv, v

    # def tssi_write_code(self,slope, intercept,slope_addr, intercept_addr):
    #     tssi_offset = bin(int(intercept,16))
    #     if int(intercept,16) > 255:
    #         tssi_offset_new = tssi_offset[:-4]
    #         tssi_offset_s = tssi_offset[-4:-3]
    #     else:
    #         tssi_offset_new = tssi_offset
    #         tssi_offset_s = 0
    #     print(tssi_offset_new)
    #     print(tssi_offset_s)
    #     print(bin(int(slope,16)))
    #     if int(tssi_offset_s) == 1:
    #         tssi_slope_new = int(slope,16) + 128
    #     else:
    #         tssi_slope_new = int(slope,16)
    #     tssi_slope_new = hex(tssi_slope_new)
    #     print(tssi_slope_new)
    #     tssi_offset_new = hex(int(tssi_offset_new,2))
    #     print(tssi_offset_new)
    #     self.__command__(f'iwpriv {band} e2p {slope_addr}={tssi_slope_new}')
    #     self.__command__(f'iwpriv {band} e2p {intercept_addr}={tssi_offset_new}')
    #     self.__command__(f'iwpriv {band} set bufferWriteBack=4')
    #     return tssi_slope_new, tssi_offset_new

def calibration():
    # calibration
    if CALI_2G == '1' and CALI_5G == '1' and CALI_6G == '1':
        cali_list = [1, 1, 1]
        band_list = [1, 2, 3]
    elif CALI_2G == '1' and CALI_5G == '1' and CALI_6G == '0':
        cali_list = [1, 1, 0]
        band_list = [1, 2, 0]
    elif CALI_2G == '1' and CALI_5G == '0' and CALI_6G == '1':
        cali_list = [1, 0, 1]
        band_list = [1, 0, 3]
    elif CALI_2G == '1' and CALI_5G == '0' and CALI_6G == '0':
        cali_list = [1, 0, 0]
        band_list = [1, 0, 0]
    elif CALI_2G == '0' and CALI_5G == '1' and CALI_6G == '1':
        cali_list = [0, 1, 1]
        band_list = [0, 2, 3]
    elif CALI_2G == '0' and CALI_5G == '1' and CALI_6G == '0':
        cali_list = [0, 1, 0]
        band_list = [0, 2, 0]
    elif CALI_2G == '0' and CALI_5G == '0' and CALI_6G == '1':
        cali_list = [0, 0, 1]
        band_list = [0, 0, 3]
    elif CALI_2G == '0' and CALI_5G == '0' and CALI_6G == '0':
        cali_list = [0, 0, 0]
        band_list = [0, 0, 0]
    else:
        band_list = []
        cali_list = []
    if band_list and cali_list is not None:
        cali_para = [[0 for cali in cali_list] for band in band_list]
        cali_para[0][0] = cali_list[0]
        cali_para[0][1] = band_list[0]
        cali_para[1][0] = cali_list[1]
        cali_para[1][1] = band_list[1]
        cali_para[2][0] = cali_list[2]
        cali_para[2][1] = band_list[2]
        logger.debug(cali_para)
        for cali, band, void in cali_para:
            cali = str(cali)
            band = str(band)
            logger.info('Band' + band)
            if cali == '1':
                if band == '1':
                    channel = 2412
                    cali_channel_list = [1,6,11]
                    cali_targetPwr_addr = ['1300']
                    cali_targetPwr0offset_addr = ['131F','1320','1321']
                    cali_targetPwr1offset_addr = ['1322','1323','1324']
                    cali_targetPwr2offset_addr = ['1325','1326','1327']
                    cali_targetPwr3offset_addr = ['1328','1329','132A']
                    cali_mode = '11g'
                    bw = '20'
                    cali_rate = '54'
                    cali_power = float(CALI_2G_POWER)
                    cali_chain_list = ['0', '1', '2', '3']
                elif band == '2':
                    channel = 5200
                    cali_channel_list = [40, 56, 72, 88, 104, 120, 136, 144, 153, 169]
                    cali_targetPwr_addr = ['1301', '1302', '1303', '1304', '1305']
                    cali_targetPwr0offset_addr = ['132B','132C','132D','132E','132F','1330','1331','1332','1333','1334']
                    cali_targetPwr1offset_addr = ['1335','1336','1337','1338','1339','133A','133B','133C','133D','133E']
                    cali_targetPwr2offset_addr = ['133F','1340','1341','1342','1343','1344','1345','1346','1347','1348']
                    cali_targetPwr3offset_addr = ['1349','134A','134B','134C','134D','134E','134F','1350','1351','1352']
                    cali_targetPwr4offset_addr = ['1353','1354','1355','1356','1357','1358','1359','135A','135B','135C']
                    cali_mode = '11a'
                    bw = '20'
                    cali_rate = '54'
                    cali_power = float(CALI_5G_POWER)
                    cali_chain_list = ['0', '1', '2', '3', '4']
                elif band == '3':
                    channel = 5930
                    cali_channel_list = [5, 21, 37, 53, 69, 85, 101, 117, 133, 149, 165, 181, 197, 213, 229]
                    cali_targetPwr_addr = ['1310', '1311', '1312', '1313', '1314', '1315', '1316', '1317']
                    cali_targetPwr0offset_addr = ['1375','1376','1377','1378','1379','137A','137B','137C','137D','137E','137F','1380','1381','1382','1383']
                    cali_targetPwr1offset_addr = ['1384','1385','1386','1387','1388','1389','138A','138B','138C','138D','138E','138F','1390','1391','1392']
                    cali_targetPwr2offset_addr = ['1393','1394','1395','1396','1397','1398','1399','139A','139B','139C','139D','139E','139F','13A0','13A1']
                    cali_targetPwr3offset_addr = ['13A2','13A3','13A4','13A5','13A6','13A7','13A8','13A9','13AA','13AB','13AC','13AD','13AE','13AF','13B0']
                    cali_mode = '11a'
                    bw = '20'
                    cali_rate = '54'
                    cali_power = float(CALI_6G_POWER)
                    cali_chain_list = ['0', '1', '2', '3']
                # dt.init_cali()
                logger.debug(band)
                logger.info('Calibration...')
                # ppm cali
                logger.info('PPM Calibration...')
                chain = '0'
                default_ppm_setting = dt.tx_ppm(channel, cali_mode, cali_rate, bw, chain)
                # get RESULT
                iq_wanted.vsa(mw_iq, cali_mode, bw, cali_rate, channel, cali_power)
                iq_wanted.analysis(cali_mode, cali_rate)
                symbol_clock_error, result = iq_wanted.get_ppm(cali_mode,'5')
                init_ppm = int(float(symbol_clock_error))
                logger.debug('Default ppm: ' + str(init_ppm))
                new_ppm_setting = init_ppm + int(default_ppm_setting)
                dt.adjust_ppm(channel, new_ppm_setting)
                time.sleep(3)
                iq_wanted.analysis(cali_mode, cali_rate)
                symbol_clock_error, result = iq_wanted.get_ppm(cali_mode, '5')
                cali_ppm = int(float(symbol_clock_error))
                logger.debug('Cali ppm: ' + str(cali_ppm))
                if cali_ppm > 5 or cali_ppm < -5:
                    logger.info(Fore.RED + 'PPM CALIBRATION FAIL' + Style.RESET_ALL)
                else:
                    dt.write_ppm(channel, new_ppm_setting, default_ppm_setting)
                    dt.bin_sync(channel)
                    logger.info(Fore.GREEN + 'PPM CALIBRATION SUCCESS' + Style.RESET_ALL)
                dt.tx_off(channel)
                # power cali
                logger.info('Power Calibration...')
                # cali_chain_list = ['2', '3']
                cali_file_name = sn + '_' + 'Cali' + '_' + now_time + '.csv'
                for cali_chain in cali_chain_list:
                    if cali_chain == '0':
                        cali_targetPwr_list = cali_targetPwr_addr
                        cali_offsetPwr_list = cali_targetPwr0offset_addr
                    elif cali_chain == '1':
                        cali_targetPwr_list = cali_targetPwr_addr
                        cali_offsetPwr_list = cali_targetPwr1offset_addr
                    elif cali_chain == '2':
                        cali_targetPwr_list = cali_targetPwr_addr
                        cali_offsetPwr_list = cali_targetPwr2offset_addr
                    elif cali_chain == '3':
                        cali_targetPwr_list = cali_targetPwr_addr
                        cali_offsetPwr_list = cali_targetPwr3offset_addr
                    elif cali_chain == '4':
                        cali_targetPwr_list = cali_targetPwr_addr
                        cali_offsetPwr_list = cali_targetPwr4offset_addr
                    cali_power_hex = re.sub('0x','',hex(int(float(cali_power)*2)))
                    for pwr_target_addr in cali_targetPwr_list:
                        dt.e2p(channel, pwr_target_addr,cali_power_hex)
                    dt.bin_sync(channel)
                    offset_count = 0
                    for cali_channel in cali_channel_list:
                        if cali_channel < 30:
                            channel = 2407 + cali_channel * 5
                        elif cali_channel >= 30 and cali_channel < 185:
                            channel = 5000 + cali_channel * 5
                        else:
                            channel = 5920 + cali_channel * 5
                        offset_addr = cali_offsetPwr_list[offset_count]
                        logger.debug(offset_addr)
                        # reset e2p default offset to 0
                        dt.e2p(channel, offset_addr, '00')
                        dt.bin_sync(channel)
                        dt.tx_off(channel)
                        dt.tx(channel, cali_mode, cali_rate, bw, cali_chain)
                        time.sleep(10)
                        iq_wanted.vsa(mw_iq, cali_mode, bw, cali_rate, channel, cali_power)
                        iq_wanted.analysis(cali_mode, cali_rate)
                        init_pwr, result = iq_wanted.get_power('1',cali_power,'2')
                        delta_pwr = float(init_pwr) - float(cali_power)
                        adjust_pwr = abs(int(delta_pwr*2))
                        # if delta_pwr> 0 and delta_pwr <= 3.5:
                        #     tag = '10'
                        #     offset = str(bin(adjust_pwr))[2:]
                        # elif delta_pwr <0 and delta_pwr>=-3.5:
                        #     tag = '11'
                        #     offset = str(bin(adjust_pwr))[2:]
                        # elif delta_pwr > 3.5:
                        #     tag = '0'
                        #     offset = '111'
                        # elif delta_pwr <-3.5:
                        #     tag = '1'
                        #     offset = '111'
                        if delta_pwr > 0:
                            tag = 128
                            offset = adjust_pwr
                        elif delta_pwr <= 0:
                            tag = 192
                            offset = adjust_pwr
                        ft_value = tag + offset
                        ft_value = hex(int(ft_value))
                        ft_value = re.sub('0x','',ft_value)
                        dt.e2p(channel, offset_addr, ft_value)
                        with open('./Result/' + cali_file_name, 'a+', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow([cali_chain, cali_channel, offset_addr, ft_value])
                        offset_count+=1
                        st.write(cali_chain, cali_channel, offset_addr, ft_value)
                dt.bin_sync(channel)
                logger.info(Fore.GREEN + 'POWER CALIBRATION SUCCESS' + Style.RESET_ALL)
            else:
                logger.info(Fore.YELLOW + 'Calibration skip' + Style.RESET_ALL)
    else:
        logger.info(Fore.YELLOW + 'Calibration skip' + Style.RESET_ALL)

def TSSI_Cali():
    if CALI_TSSI == '1':
        logger.info('TSSI CALIBRATION')
        # tssi cali
        band = 'rai0'
        cali_chain_list = ['0','1','2','3']
        # cali_chain_list = ['2','3']
        group_list = [36, 52, 100, 116, 132, 149]
        group_slope_chian0 = ['962','964','968','96A','96C','96E']
        group_offset_chian0 = ['963','965','969','96B','96D','96F']
        group_slope_chian1 = ['972','974','978','97A','97C','97E']
        group_offset_chian1 = ['973','975','979','97B','97D','97F']
        group_slope_chian2 = ['982','984','988','98A','98C','98E']
        group_offset_chian2 = ['983','985','989','98B','98D','98F']
        group_slope_chian3 = ['992','994','998','99A','99C','99E']
        group_offset_chian3 = ['993','995','999','99B','99D','99F']
        i = 0
        power_list = [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30]
        
        dt.tssi_on_detector()
        dt.tssi_on_conf()
        dt.tssi_on_offset2zero()
        dt.tssi_on_disComp()
        tssi_file_name = sn + '_' + 'TSSI_Slope' + '_' + now_time + '.csv'
        for chain in cali_chain_list:
            for group in group_list:
                if chain == '0':
                    slope_addr = group_slope_chian0[i]
                    intercept_addr = group_offset_chian0[i]
                elif chain == '1':
                    slope_addr = group_slope_chian1[i]
                    intercept_addr = group_offset_chian1[i]
                elif chain == '2':
                    slope_addr = group_slope_chian2[i]
                    intercept_addr = group_offset_chian2[i]
                elif chain == '3':
                    slope_addr = group_slope_chian3[i]
                    intercept_addr = group_offset_chian3[i]
                meas_pwr = []
                dBv_value = []
                channel = 5000 + group*5
                logger.debug(channel)
                dt.tx(channel, '11a', 54, '20', chain)
                for power in power_list:
                    # take power
                    dt.adjust_power(chain,power)
                    iq_wanted.vsa(mw_iq, '11a', '20', 7, channel, power)
                    iq_wanted.analysis('11a', 7)
                    default_pwr, result_pwr = iq_wanted.get_power('1',power,2)
                    # read tssi dBv
                    tssi_dBv, v = dt.tssi_on_readdBv(chain)
                    meas_pwr.append(float(default_pwr))
                    dBv_value.append(float(v))  
                    with open('./Result/' + tssi_file_name, 'a+', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(
                            [chain, group, power, default_pwr, tssi_dBv, v])
                x = np.array(meas_pwr)
                ydata = np.array(dBv_value)
                slope, intercept, r_value, p_value, std_err = linregress(x,ydata)
                print(linregress(x,ydata))
                slope_dec = linregress(x,ydata)[0]
                intercept_dec = linregress(x,ydata)[1]
                slope_act = round(slope_dec*64,0)/64
                intercpet_act = round(intercept_dec*32,0)/32
                slope_hex = hex(int(slope_act*64))
                if intercpet_act < 0:
                    intercpet_hex = hex(int(intercpet_act*32+4096))
                else:
                    intercpet_hex = hex(int(intercpet_act*32))
                slope_new, offset_new = dt.tssi_write_code(slope_hex, intercpet_hex, slope_addr, intercept_addr)
                with open('./Result/' + tssi_file_name, 'a+', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(
                            [chain, group, slope_dec, intercept_dec, slope_hex, intercpet_hex, slope_new, offset_new])
            i+=1

def CVT_Cali():
    band_list = ['0', '1']
    cali_file_name = sn + '_' + 'CVT_Cali' + '_' + now_time + '.csv'
    for band in band_list:
        if band == '0':
            cali_mode = '11g'
            cali_rate = '54'
            bw = '20'
            cali_power = float(CALI_2G_POWER)
            cali_chain_list = ['0', '1', '2', '3']
            cali_channel_list = [7]
            cali_CVT_addr0 = ['1670']
            cali_CVT_addr1 = ['1671']
            cali_CVT_addr2 = ['1672']
            cali_CVT_addr3 = ['1673']
        elif band == '1': 
            cali_power = float(CALI_5G_POWER)
            cali_chain_list = ['0', '1', '2', '3', '4']
            cali_channel_list = [40, 56, 72, 104, 120, 136, 153, 169, 50, 114]
            cali_CVT_addr0 = ['1678','1679','167A','167B','167C','167D','167E','167F','1680','1682']
            cali_CVT_addr1 = ['1678','1679','167A','167B','167C','167D','167E','167F','1680','1681']
            cali_CVT_addr2 = ['1678','1679','167A','167B','167C','167D','167E','167F','1680','1681']
            cali_CVT_addr3 = ['1678','1679','167A','167B','167C','167D','167E','167F','1680','1681']
            cali_CVT_addr4 = ['1678','1679','167A','167B','167C','167D','167E','167F','1680','1681']
        for cali_chain in cali_chain_list:
            if cali_chain == '0':
                cali_CVT_addr = cali_CVT_addr0
            elif cali_chain == '1':
                cali_CVT_addr = cali_CVT_addr1
            elif cali_chain == '2':
                cali_CVT_addr = cali_CVT_addr2
            elif cali_chain == '3':
                cali_CVT_addr = cali_CVT_addr3
            elif cali_chain == '4':
                cali_CVT_addr = cali_CVT_addr4
            offset_count = 0
            for cali_channel in cali_channel_list:
                if cali_channel < 30:
                    channel = 2407 + cali_channel * 5
                elif cali_channel >= 30 and cali_channel < 185:
                    channel = 5000 + cali_channel * 5
                    if channel == 5250 or channel == 5570:
                        cali_mode = '11ax'
                        cali_rate = '5'
                        bw = '160'
                    else:
                        cali_mode = '11a'
                        cali_rate = '54'
                        bw = '20'
                else:
                    channel = 5920 + cali_channel * 5
                dt.tx(channel, cali_mode, cali_rate, bw, cali_chain)
                iq_wanted.vsa(mw_iq, cali_mode, bw, cali_rate, channel, cali_power)
                iq_wanted.analysis(cali_mode, cali_rate)
                init_pwr, result = iq_wanted.get_power('1',cali_power,'2')
                delta_pwr = float(init_pwr) - float(cali_power)
                adjust_pwr = abs(int(delta_pwr*2))
                if delta_pwr > 0:
                    tag = 128
                    offset = adjust_pwr
                elif delta_pwr <= 0:
                    tag = 192
                    offset = adjust_pwr
                ft_value = tag + offset
                ft_value = hex(int(ft_value))
                ft_value = re.sub('0x','',ft_value)
                offset_addr = cali_CVT_addr[offset_count]
                logger.debug(offset_addr)
                dt.e2p(channel, offset_addr, ft_value)
                with open('./Result/' + cali_file_name, 'a+', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([cali_chain, channel, offset_addr, ft_value])
                offset_count+=1
                st.write([cali_chain, channel, offset_addr, ft_value])        
    dt.bin_sync(channel)
    logger.info(Fore.GREEN + 'CVT CALIBRATION SUCCESS' + Style.RESET_ALL)


# define rate
# wifi1-?, wifi2-11b, wifi3-11ag,wifi4-11n, wifi5-11ac, wifi6-11ax
rate_11b = [1.0, 2.0, 5.5, 11.0]
rate_11ag = [6, 9, 12, 18, 24, 36, 48, 54]
rate_11n = [0, 1, 2, 3, 4, 5, 6, 7]
rate_11ac = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
rate_11ax = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] 
rate_11be = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13] 

target_pwr_1M, target_pwr_2M, target_pwr_5_5M, target_pwr_11M, target_pwr_6M, target_pwr_9M, \
    target_pwr_12M, target_pwr_18M, target_pwr_24M, target_pwr_36M, target_pwr_48M, target_pwr_54M, \
    target_pwr_HT20_MCS0, target_pwr_HT20_MCS1, target_pwr_HT20_MCS2, target_pwr_HT20_MCS3, \
    target_pwr_HT20_MCS4, target_pwr_HT20_MCS5, target_pwr_HT20_MCS6, target_pwr_HT20_MCS7, \
    target_pwr_HT40_MCS0, target_pwr_HT40_MCS1, target_pwr_HT40_MCS2, target_pwr_HT40_MCS3, \
    target_pwr_HT40_MCS4, target_pwr_HT40_MCS5, target_pwr_HT40_MCS6, target_pwr_HT40_MCS7, \
    target_pwr_VHT20_MCS0, target_pwr_VHT20_MCS1, target_pwr_VHT20_MCS2, target_pwr_VHT20_MCS3, \
    target_pwr_VHT20_MCS4, target_pwr_VHT20_MCS5, target_pwr_VHT20_MCS6, target_pwr_VHT20_MCS7, \
    target_pwr_VHT20_MCS8, target_pwr_VHT40_MCS0, target_pwr_VHT40_MCS1, target_pwr_VHT40_MCS2, \
    target_pwr_VHT40_MCS3, target_pwr_VHT40_MCS4, target_pwr_VHT40_MCS5, target_pwr_VHT40_MCS6, \
    target_pwr_VHT40_MCS7, target_pwr_VHT40_MCS8, target_pwr_VHT40_MCS9, target_pwr_VHT80_MCS0, \
    target_pwr_VHT80_MCS1, target_pwr_VHT80_MCS2, target_pwr_VHT80_MCS3, target_pwr_VHT80_MCS4, \
    target_pwr_VHT80_MCS5, target_pwr_VHT80_MCS6, target_pwr_VHT80_MCS7, target_pwr_VHT80_MCS8, \
    target_pwr_VHT80_MCS9, \
    target_pwr_VHT160_MCS0, target_pwr_VHT160_MCS1, target_pwr_VHT160_MCS2, target_pwr_VHT160_MCS3, \
    target_pwr_VHT160_MCS4, target_pwr_VHT160_MCS5, target_pwr_VHT160_MCS6, target_pwr_VHT160_MCS7, \
    target_pwr_VHT160_MCS8, target_pwr_VHT160_MCS9, target_pwr_HE20_MCS0, target_pwr_HE20_MCS1, \
    target_pwr_HE20_MCS2, target_pwr_HE20_MCS3, target_pwr_HE20_MCS4, target_pwr_HE20_MCS5, \
    target_pwr_HE20_MCS6, target_pwr_HE20_MCS7, target_pwr_HE20_MCS8, target_pwr_HE20_MCS9, target_pwr_HE20_MCS10, \
    target_pwr_HE20_MCS11, target_pwr_HE40_MCS0, target_pwr_HE40_MCS1, target_pwr_HE40_MCS2, target_pwr_HE40_MCS3, \
    target_pwr_HE40_MCS4, target_pwr_HE40_MCS5, target_pwr_HE40_MCS6, target_pwr_HE40_MCS7, target_pwr_HE40_MCS8, \
    target_pwr_HE40_MCS9, target_pwr_HE40_MCS10, target_pwr_HE40_MCS11, target_pwr_HE80_MCS0, target_pwr_HE80_MCS1, \
    target_pwr_HE80_MCS2, target_pwr_HE80_MCS3, target_pwr_HE80_MCS4, target_pwr_HE80_MCS5, target_pwr_HE80_MCS6, \
    target_pwr_HE80_MCS7, target_pwr_HE80_MCS8, target_pwr_HE80_MCS9, target_pwr_HE80_MCS10, target_pwr_HE80_MCS11, \
    target_pwr_HE160_MCS0, target_pwr_HE160_MCS1, target_pwr_HE160_MCS2, target_pwr_HE160_MCS3, target_pwr_HE160_MCS4, \
    target_pwr_HE160_MCS5, target_pwr_HE160_MCS6, target_pwr_HE160_MCS7, target_pwr_HE160_MCS8, target_pwr_HE160_MCS9, \
    target_pwr_HE160_MCS10, target_pwr_HE160_MCS11, \
    target_pwr_EHT20_MCS0, target_pwr_EHT20_MCS1, target_pwr_EHT20_MCS2, target_pwr_EHT20_MCS3, target_pwr_EHT20_MCS4, \
    target_pwr_EHT20_MCS5, target_pwr_EHT20_MCS6, target_pwr_EHT20_MCS7, target_pwr_EHT20_MCS8, target_pwr_EHT20_MCS9, \
    target_pwr_EHT20_MCS10, target_pwr_EHT20_MCS11, target_pwr_EHT20_MCS12, target_pwr_EHT20_MCS13, \
    target_pwr_EHT40_MCS0, target_pwr_EHT40_MCS1, target_pwr_EHT40_MCS2, target_pwr_EHT40_MCS3, \
    target_pwr_EHT40_MCS4, target_pwr_EHT40_MCS5, target_pwr_EHT40_MCS6, target_pwr_EHT40_MCS7, target_pwr_EHT40_MCS8, \
    target_pwr_EHT40_MCS9, target_pwr_EHT40_MCS10, target_pwr_EHT40_MCS11, target_pwr_EHT40_MCS12, target_pwr_EHT40_MCS13, \
    target_pwr_EHT80_MCS0, target_pwr_EHT80_MCS1, target_pwr_EHT80_MCS2, target_pwr_EHT80_MCS3, target_pwr_EHT80_MCS4, \
    target_pwr_EHT80_MCS5, target_pwr_EHT80_MCS6, target_pwr_EHT80_MCS7, target_pwr_EHT80_MCS8, target_pwr_EHT80_MCS9, \
    target_pwr_EHT80_MCS10, target_pwr_EHT80_MCS11, target_pwr_EHT80_MCS12, target_pwr_EHT80_MCS13, \
    target_pwr_EHT160_MCS0, target_pwr_EHT160_MCS1, target_pwr_EHT160_MCS2, target_pwr_EHT160_MCS3, target_pwr_EHT160_MCS4, \
    target_pwr_EHT160_MCS5, target_pwr_EHT160_MCS6, target_pwr_EHT160_MCS7, target_pwr_EHT160_MCS8, target_pwr_EHT160_MCS9, \
    target_pwr_EHT160_MCS10, target_pwr_EHT160_MCS11, target_pwr_EHT160_MCS12, target_pwr_EHT160_MCS13, \
    target_pwr_EHT320_MCS0, target_pwr_EHT320_MCS1, target_pwr_EHT320_MCS2, target_pwr_EHT320_MCS3, target_pwr_EHT320_MCS4, \
    target_pwr_EHT320_MCS5, target_pwr_EHT320_MCS6, target_pwr_EHT320_MCS7, target_pwr_EHT320_MCS8, target_pwr_EHT320_MCS9, \
    target_pwr_EHT320_MCS10, target_pwr_EHT320_MCS11, target_pwr_EHT320_MCS12, target_pwr_EHT320_MCS13, = [None] * 185

target_EVM_1M, target_EVM_2M, target_EVM_5_5M, target_EVM_11M, target_EVM_6M, target_EVM_9M, \
    target_EVM_12M, target_EVM_18M, target_EVM_24M, target_EVM_36M, target_EVM_48M, target_EVM_54M, \
    target_EVM_HT20_MCS0, target_EVM_HT20_MCS1, target_EVM_HT20_MCS2, target_EVM_HT20_MCS3, \
    target_EVM_HT20_MCS4, target_EVM_HT20_MCS5, target_EVM_HT20_MCS6, target_EVM_HT20_MCS7, \
    target_EVM_HT40_MCS0, target_EVM_HT40_MCS1, target_EVM_HT40_MCS2, target_EVM_HT40_MCS3, \
    target_EVM_HT40_MCS4, target_EVM_HT40_MCS5, target_EVM_HT40_MCS6, target_EVM_HT40_MCS7, \
    target_EVM_VHT20_MCS0, target_EVM_VHT20_MCS1, target_EVM_VHT20_MCS2, target_EVM_VHT20_MCS3, \
    target_EVM_VHT20_MCS4, target_EVM_VHT20_MCS5, target_EVM_VHT20_MCS6, target_EVM_VHT20_MCS7, \
    target_EVM_VHT20_MCS8, target_EVM_VHT40_MCS0, target_EVM_VHT40_MCS1, target_EVM_VHT40_MCS2, \
    target_EVM_VHT40_MCS3, target_EVM_VHT40_MCS4, target_EVM_VHT40_MCS5, target_EVM_VHT40_MCS6, \
    target_EVM_VHT40_MCS7, target_EVM_VHT40_MCS8, target_EVM_VHT40_MCS9, target_EVM_VHT80_MCS0, \
    target_EVM_VHT80_MCS1, target_EVM_VHT80_MCS2, target_EVM_VHT80_MCS3, target_EVM_VHT80_MCS4, \
    target_EVM_VHT80_MCS5, target_EVM_VHT80_MCS6, target_EVM_VHT80_MCS7, target_EVM_VHT80_MCS8, \
    target_EVM_VHT80_MCS9, \
    target_EVM_VHT160_MCS0, target_EVM_VHT160_MCS1, target_EVM_VHT160_MCS2, target_EVM_VHT160_MCS3, \
    target_EVM_VHT160_MCS4, target_EVM_VHT160_MCS5, target_EVM_VHT160_MCS6, target_EVM_VHT160_MCS7, \
    target_EVM_VHT160_MCS8, target_EVM_VHT160_MCS9, target_EVM_HE20_MCS0, target_EVM_HE20_MCS1, \
    target_EVM_HE20_MCS2, target_EVM_HE20_MCS3, target_EVM_HE20_MCS4, target_EVM_HE20_MCS5, \
    target_EVM_HE20_MCS6, target_EVM_HE20_MCS7, target_EVM_HE20_MCS8, target_EVM_HE20_MCS9, target_EVM_HE20_MCS10, \
    target_EVM_HE20_MCS11, target_EVM_HE40_MCS0, target_EVM_HE40_MCS1, target_EVM_HE40_MCS2, target_EVM_HE40_MCS3, \
    target_EVM_HE40_MCS4, target_EVM_HE40_MCS5, target_EVM_HE40_MCS6, target_EVM_HE40_MCS7, target_EVM_HE40_MCS8, \
    target_EVM_HE40_MCS9, target_EVM_HE40_MCS10, target_EVM_HE40_MCS11, target_EVM_HE80_MCS0, target_EVM_HE80_MCS1, \
    target_EVM_HE80_MCS2, target_EVM_HE80_MCS3, target_EVM_HE80_MCS4, target_EVM_HE80_MCS5, target_EVM_HE80_MCS6, \
    target_EVM_HE80_MCS7, target_EVM_HE80_MCS8, target_EVM_HE80_MCS9, target_EVM_HE80_MCS10, target_EVM_HE80_MCS11, \
    target_EVM_HE160_MCS0, target_EVM_HE160_MCS1, target_EVM_HE160_MCS2, target_EVM_HE160_MCS3, target_EVM_HE160_MCS4, \
    target_EVM_HE160_MCS5, target_EVM_HE160_MCS6, target_EVM_HE160_MCS7, target_EVM_HE160_MCS8, target_EVM_HE160_MCS9, \
    target_EVM_HE160_MCS10, target_EVM_HE160_MCS11, \
    target_EVM_EHT20_MCS0, target_EVM_EHT20_MCS1, target_EVM_EHT20_MCS2, target_EVM_EHT20_MCS3, target_EVM_EHT20_MCS4, \
    target_EVM_EHT20_MCS5, target_EVM_EHT20_MCS6, target_EVM_EHT20_MCS7, target_EVM_EHT20_MCS8, target_EVM_EHT20_MCS9, \
    target_EVM_EHT20_MCS10, target_EVM_EHT20_MCS11, target_EVM_EHT20_MCS12, target_EVM_EHT20_MCS13, \
    target_EVM_EHT40_MCS0, target_EVM_EHT40_MCS1, target_EVM_EHT40_MCS2, target_EVM_EHT40_MCS3, \
    target_EVM_EHT40_MCS4, target_EVM_EHT40_MCS5, target_EVM_EHT40_MCS6, target_EVM_EHT40_MCS7, target_EVM_EHT40_MCS8, \
    target_EVM_EHT40_MCS9, target_EVM_EHT40_MCS10, target_EVM_EHT40_MCS11, target_EVM_EHT40_MCS12, target_EVM_EHT40_MCS13, \
    target_EVM_EHT80_MCS0, target_EVM_EHT80_MCS1, target_EVM_EHT80_MCS2, target_EVM_EHT80_MCS3, target_EVM_EHT80_MCS4, \
    target_EVM_EHT80_MCS5, target_EVM_EHT80_MCS6, target_EVM_EHT80_MCS7, target_EVM_EHT80_MCS8, target_EVM_EHT80_MCS9, \
    target_EVM_EHT80_MCS10, target_EVM_EHT80_MCS11, target_EVM_EHT80_MCS12, target_EVM_EHT80_MCS13, \
    target_EVM_EHT160_MCS0, target_EVM_EHT160_MCS1, target_EVM_EHT160_MCS2, target_EVM_EHT160_MCS3, target_EVM_EHT160_MCS4, \
    target_EVM_EHT160_MCS5, target_EVM_EHT160_MCS6, target_EVM_EHT160_MCS7, target_EVM_EHT160_MCS8, target_EVM_EHT160_MCS9, \
    target_EVM_EHT160_MCS10, target_EVM_EHT160_MCS11, target_EVM_EHT160_MCS12, target_EVM_EHT160_MCS13, \
    target_EVM_EHT320_MCS0, target_EVM_EHT320_MCS1, target_EVM_EHT320_MCS2, target_EVM_EHT320_MCS3, target_EVM_EHT320_MCS4, \
    target_EVM_EHT320_MCS5, target_EVM_EHT320_MCS6, target_EVM_EHT320_MCS7, target_EVM_EHT320_MCS8, target_EVM_EHT320_MCS9, \
    target_EVM_EHT320_MCS10, target_EVM_EHT320_MCS11, target_EVM_EHT320_MCS12, target_EVM_EHT320_MCS13 = [None] * 185

target_sens_1M, target_sens_2M, target_sens_5_5M, target_sens_11M, target_sens_6M, target_sens_9M, \
    target_sens_12M, target_sens_18M, target_sens_24M, target_sens_36M, target_sens_48M, target_sens_54M, \
    target_sens_HT20_MCS0, target_sens_HT20_MCS1, target_sens_HT20_MCS2, target_sens_HT20_MCS3, \
    target_sens_HT20_MCS4, target_sens_HT20_MCS5, target_sens_HT20_MCS6, target_sens_HT20_MCS7, \
    target_sens_HT40_MCS0, target_sens_HT40_MCS1, target_sens_HT40_MCS2, target_sens_HT40_MCS3, \
    target_sens_HT40_MCS4, target_sens_HT40_MCS5, target_sens_HT40_MCS6, target_sens_HT40_MCS7, \
    target_sens_VHT20_MCS0, target_sens_VHT20_MCS1, target_sens_VHT20_MCS2, target_sens_VHT20_MCS3, \
    target_sens_VHT20_MCS4, target_sens_VHT20_MCS5, target_sens_VHT20_MCS6, target_sens_VHT20_MCS7, \
    target_sens_VHT20_MCS8, target_sens_VHT40_MCS0, target_sens_VHT40_MCS1, target_sens_VHT40_MCS2, \
    target_sens_VHT40_MCS3, target_sens_VHT40_MCS4, target_sens_VHT40_MCS5, target_sens_VHT40_MCS6, \
    target_sens_VHT40_MCS7, target_sens_VHT40_MCS8, target_sens_VHT40_MCS9, target_sens_VHT80_MCS0, \
    target_sens_VHT80_MCS1, target_sens_VHT80_MCS2, target_sens_VHT80_MCS3, target_sens_VHT80_MCS4, \
    target_sens_VHT80_MCS5, target_sens_VHT80_MCS6, target_sens_VHT80_MCS7, target_sens_VHT80_MCS8, \
    target_sens_VHT80_MCS9, \
    target_sens_VHT160_MCS0, target_sens_VHT160_MCS1, target_sens_VHT160_MCS2, target_sens_VHT160_MCS3, \
    target_sens_VHT160_MCS4, target_sens_VHT160_MCS5, target_sens_VHT160_MCS6, target_sens_VHT160_MCS7, \
    target_sens_VHT160_MCS8, target_sens_VHT160_MCS9, target_sens_HE20_MCS0, target_sens_HE20_MCS1, \
    target_sens_HE20_MCS2, target_sens_HE20_MCS3, target_sens_HE20_MCS4, target_sens_HE20_MCS5, \
    target_sens_HE20_MCS6, target_sens_HE20_MCS7, target_sens_HE20_MCS8, target_sens_HE20_MCS9, target_sens_HE20_MCS10, \
    target_sens_HE20_MCS11, target_sens_HE40_MCS0, target_sens_HE40_MCS1, target_sens_HE40_MCS2, target_sens_HE40_MCS3, \
    target_sens_HE40_MCS4, target_sens_HE40_MCS5, target_sens_HE40_MCS6, target_sens_HE40_MCS7, target_sens_HE40_MCS8, \
    target_sens_HE40_MCS9, target_sens_HE40_MCS10, target_sens_HE40_MCS11, target_sens_HE80_MCS0, target_sens_HE80_MCS1, \
    target_sens_HE80_MCS2, target_sens_HE80_MCS3, target_sens_HE80_MCS4, target_sens_HE80_MCS5, target_sens_HE80_MCS6, \
    target_sens_HE80_MCS7, target_sens_HE80_MCS8, target_sens_HE80_MCS9, target_sens_HE80_MCS10, target_sens_HE80_MCS11, \
    target_sens_HE160_MCS0, target_sens_HE160_MCS1, target_sens_HE160_MCS2, target_sens_HE160_MCS3, target_sens_HE160_MCS4, \
    target_sens_HE160_MCS5, target_sens_HE160_MCS6, target_sens_HE160_MCS7, target_sens_HE160_MCS8, target_sens_HE160_MCS9, \
    target_sens_HE160_MCS10, target_sens_HE160_MCS11, \
    target_sens_EHT20_MCS0, target_sens_EHT20_MCS1, target_sens_EHT20_MCS2, target_sens_EHT20_MCS3, target_sens_EHT20_MCS4, \
    target_sens_EHT20_MCS5, target_sens_EHT20_MCS6, target_sens_EHT20_MCS7, target_sens_EHT20_MCS8, target_sens_EHT20_MCS9, \
    target_sens_EHT20_MCS10, target_sens_EHT20_MCS11, target_sens_EHT20_MCS12, target_sens_EHT20_MCS13, \
    target_sens_EHT40_MCS0, target_sens_EHT40_MCS1, target_sens_EHT40_MCS2, target_sens_EHT40_MCS3, \
    target_sens_EHT40_MCS4, target_sens_EHT40_MCS5, target_sens_EHT40_MCS6, target_sens_EHT40_MCS7, target_sens_EHT40_MCS8, \
    target_sens_EHT40_MCS9, target_sens_EHT40_MCS10, target_sens_EHT40_MCS11, target_sens_EHT40_MCS12, target_sens_EHT40_MCS13, \
    target_sens_EHT80_MCS0, target_sens_EHT80_MCS1, target_sens_EHT80_MCS2, target_sens_EHT80_MCS3, target_sens_EHT80_MCS4, \
    target_sens_EHT80_MCS5, target_sens_EHT80_MCS6, target_sens_EHT80_MCS7, target_sens_EHT80_MCS8, target_sens_EHT80_MCS9, \
    target_sens_EHT80_MCS10, target_sens_EHT80_MCS11, target_sens_EHT80_MCS12, target_sens_EHT80_MCS13, \
    target_sens_EHT160_MCS0, target_sens_EHT160_MCS1, target_sens_EHT160_MCS2, target_sens_EHT160_MCS3, target_sens_EHT160_MCS4, \
    target_sens_EHT160_MCS5, target_sens_EHT160_MCS6, target_sens_EHT160_MCS7, target_sens_EHT160_MCS8, target_sens_EHT160_MCS9, \
    target_sens_EHT160_MCS10, target_sens_EHT160_MCS11, target_sens_EHT160_MCS12, target_sens_EHT160_MCS13, \
    target_sens_EHT320_MCS0, target_sens_EHT320_MCS1, target_sens_EHT320_MCS2, target_sens_EHT320_MCS3, target_sens_EHT320_MCS4, \
    target_sens_EHT320_MCS5, target_sens_EHT320_MCS6, target_sens_EHT320_MCS7, target_sens_EHT320_MCS8, target_sens_EHT320_MCS9, \
    target_sens_EHT320_MCS10, target_sens_EHT320_MCS11, target_sens_EHT320_MCS12, target_sens_EHT320_MCS13 = [None] * 185

target_MAX_1M, target_MAX_2M, target_MAX_5_5M, target_MAX_11M, target_MAX_6M, target_MAX_9M, target_MAX_12M, \
    target_MAX_18M, target_MAX_24M, target_MAX_36M, target_MAX_48M, target_MAX_54M, target_MAX_HT20_MCS0, \
    target_MAX_HT20_MCS1, target_MAX_HT20_MCS2, target_MAX_HT20_MCS3, target_MAX_HT20_MCS4, target_MAX_HT20_MCS5, \
    target_MAX_HT20_MCS6, target_MAX_HT20_MCS7, target_MAX_HT40_MCS0, target_MAX_HT40_MCS1, target_MAX_HT40_MCS2, \
    target_MAX_HT40_MCS3, target_MAX_HT40_MCS4, target_MAX_HT40_MCS5, target_MAX_HT40_MCS6, target_MAX_HT40_MCS7, \
    target_MAX_VHT20_MCS0, target_MAX_VHT20_MCS1, target_MAX_VHT20_MCS2, target_MAX_VHT20_MCS3, target_MAX_VHT20_MCS4, \
    target_MAX_VHT20_MCS5, target_MAX_VHT20_MCS6, target_MAX_VHT20_MCS7, target_MAX_VHT20_MCS8, target_MAX_VHT40_MCS0, \
    target_MAX_VHT40_MCS1, target_MAX_VHT40_MCS2, target_MAX_VHT40_MCS3, target_MAX_VHT40_MCS4, target_MAX_VHT40_MCS5, \
    target_MAX_VHT40_MCS6, target_MAX_VHT40_MCS7, target_MAX_VHT40_MCS8, target_MAX_VHT40_MCS9, target_MAX_VHT80_MCS0, \
    target_MAX_VHT80_MCS1, target_MAX_VHT80_MCS2, target_MAX_VHT80_MCS3, target_MAX_VHT80_MCS4, target_MAX_VHT80_MCS5, \
    target_MAX_VHT80_MCS6, target_MAX_VHT80_MCS7, target_MAX_VHT80_MCS8, target_MAX_VHT80_MCS9, \
    target_MAX_VHT160_MCS0, target_MAX_VHT160_MCS1, target_MAX_VHT160_MCS2, target_MAX_VHT160_MCS3, \
    target_MAX_VHT160_MCS4, target_MAX_VHT160_MCS5, target_MAX_VHT160_MCS6, target_MAX_VHT160_MCS7, \
    target_MAX_VHT160_MCS8, target_MAX_VHT160_MCS9, target_MAX_HE20_MCS0, target_MAX_HE20_MCS1, target_MAX_HE20_MCS2, \
    target_MAX_HE20_MCS3, target_MAX_HE20_MCS4, target_MAX_HE20_MCS5, \
    target_MAX_HE20_MCS6, target_MAX_HE20_MCS7, target_MAX_HE20_MCS8, target_MAX_HE20_MCS9, target_MAX_HE20_MCS10, \
    target_MAX_HE20_MCS11, target_MAX_HE40_MCS0, target_MAX_HE40_MCS1, target_MAX_HE40_MCS2, target_MAX_HE40_MCS3, \
    target_MAX_HE40_MCS4, target_MAX_HE40_MCS5, target_MAX_HE40_MCS6, target_MAX_HE40_MCS7, target_MAX_HE40_MCS8, \
    target_MAX_HE40_MCS9, target_MAX_HE40_MCS10, target_MAX_HE40_MCS11, target_MAX_HE80_MCS0, target_MAX_HE80_MCS1, \
    target_MAX_HE80_MCS2, target_MAX_HE80_MCS3, target_MAX_HE80_MCS4, target_MAX_HE80_MCS5, target_MAX_HE80_MCS6, \
    target_MAX_HE80_MCS7, target_MAX_HE80_MCS8, target_MAX_HE80_MCS9, target_MAX_HE80_MCS10, target_MAX_HE80_MCS11, \
    target_MAX_HE160_MCS0, target_MAX_HE160_MCS1, target_MAX_HE160_MCS2, target_MAX_HE160_MCS3, target_MAX_HE160_MCS4, \
    target_MAX_HE160_MCS5, target_MAX_HE160_MCS6, target_MAX_HE160_MCS7, target_MAX_HE160_MCS8, target_MAX_HE160_MCS9, \
    target_MAX_HE160_MCS10, target_MAX_HE160_MCS11 = [None] * 115

target_aj_1M, target_aj_2M, target_aj_5_5M, target_aj_11M, target_aj_6M, target_aj_9M, target_aj_12M, \
    target_aj_18M, target_aj_24M, target_aj_36M, target_aj_48M, target_aj_54M, target_aj_HT20_MCS0, \
    target_aj_HT20_MCS1, target_aj_HT20_MCS2, target_aj_HT20_MCS3, target_aj_HT20_MCS4, target_aj_HT20_MCS5, \
    target_aj_HT20_MCS6, target_aj_HT20_MCS7, target_aj_HT40_MCS0, target_aj_HT40_MCS1, target_aj_HT40_MCS2, \
    target_aj_HT40_MCS3, target_aj_HT40_MCS4, target_aj_HT40_MCS5, target_aj_HT40_MCS6, target_aj_HT40_MCS7, \
    target_aj_VHT20_MCS0, target_aj_VHT20_MCS1, target_aj_VHT20_MCS2, target_aj_VHT20_MCS3, target_aj_VHT20_MCS4, \
    target_aj_VHT20_MCS5, target_aj_VHT20_MCS6, target_aj_VHT20_MCS7, target_aj_VHT20_MCS8, target_aj_VHT40_MCS0, \
    target_aj_VHT40_MCS1, target_aj_VHT40_MCS2, target_aj_VHT40_MCS3, target_aj_VHT40_MCS4, target_aj_VHT40_MCS5, \
    target_aj_VHT40_MCS6, target_aj_VHT40_MCS7, target_aj_VHT40_MCS8, target_aj_VHT40_MCS9, target_aj_VHT80_MCS0, \
    target_aj_VHT80_MCS1, target_aj_VHT80_MCS2, target_aj_VHT80_MCS3, target_aj_VHT80_MCS4, target_aj_VHT80_MCS5, \
    target_aj_VHT80_MCS6, target_aj_VHT80_MCS7, target_aj_VHT80_MCS8, target_aj_VHT80_MCS9, \
    target_aj_VHT160_MCS0, target_aj_VHT160_MCS1, target_aj_VHT160_MCS2, target_aj_VHT160_MCS3, \
    target_aj_VHT160_MCS4, target_aj_VHT160_MCS5, target_aj_VHT160_MCS6, target_aj_VHT160_MCS7, \
    target_aj_VHT160_MCS8, target_aj_VHT160_MCS9, target_aj_HE20_MCS0, target_aj_HE20_MCS1, target_aj_HE20_MCS2, \
    target_aj_HE20_MCS3, target_aj_HE20_MCS4, target_aj_HE20_MCS5, \
    target_aj_HE20_MCS6, target_aj_HE20_MCS7, target_aj_HE20_MCS8, target_aj_HE20_MCS9, target_aj_HE20_MCS10, \
    target_aj_HE20_MCS11, target_aj_HE40_MCS0, target_aj_HE40_MCS1, target_aj_HE40_MCS2, target_aj_HE40_MCS3, \
    target_aj_HE40_MCS4, target_aj_HE40_MCS5, target_aj_HE40_MCS6, target_aj_HE40_MCS7, target_aj_HE40_MCS8, \
    target_aj_HE40_MCS9, target_aj_HE40_MCS10, target_aj_HE40_MCS11, target_aj_HE80_MCS0, target_aj_HE80_MCS1, \
    target_aj_HE80_MCS2, target_aj_HE80_MCS3, target_aj_HE80_MCS4, target_aj_HE80_MCS5, target_aj_HE80_MCS6, \
    target_aj_HE80_MCS7, target_aj_HE80_MCS8, target_aj_HE80_MCS9, target_aj_HE80_MCS10, target_aj_HE80_MCS11, \
    target_aj_HE160_MCS0, target_aj_HE160_MCS1, target_aj_HE160_MCS2, target_aj_HE160_MCS3, target_aj_HE160_MCS4, \
    target_aj_HE160_MCS5, target_aj_HE160_MCS6, target_aj_HE160_MCS7, target_aj_HE160_MCS8, target_aj_HE160_MCS9, \
    target_aj_HE160_MCS10, target_aj_HE160_MCS11 = [None] * 115

target_naj_1M, target_naj_2M, target_naj_5_5M, target_naj_11M, target_naj_6M, target_naj_9M, target_naj_12M, \
    target_naj_18M, target_naj_24M, target_naj_36M, target_naj_48M, target_naj_54M, target_naj_HT20_MCS0, \
    target_naj_HT20_MCS1, target_naj_HT20_MCS2, target_naj_HT20_MCS3, target_naj_HT20_MCS4, target_naj_HT20_MCS5, \
    target_naj_HT20_MCS6, target_naj_HT20_MCS7, target_naj_HT40_MCS0, target_naj_HT40_MCS1, target_naj_HT40_MCS2, \
    target_naj_HT40_MCS3, target_naj_HT40_MCS4, target_naj_HT40_MCS5, target_naj_HT40_MCS6, target_naj_HT40_MCS7, \
    target_naj_VHT20_MCS0, target_naj_VHT20_MCS1, target_naj_VHT20_MCS2, target_naj_VHT20_MCS3, target_naj_VHT20_MCS4, \
    target_naj_VHT20_MCS5, target_naj_VHT20_MCS6, target_naj_VHT20_MCS7, target_naj_VHT20_MCS8, target_naj_VHT40_MCS0, \
    target_naj_VHT40_MCS1, target_naj_VHT40_MCS2, target_naj_VHT40_MCS3, target_naj_VHT40_MCS4, target_naj_VHT40_MCS5, \
    target_naj_VHT40_MCS6, target_naj_VHT40_MCS7, target_naj_VHT40_MCS8, target_naj_VHT40_MCS9, target_naj_VHT80_MCS0, \
    target_naj_VHT80_MCS1, target_naj_VHT80_MCS2, target_naj_VHT80_MCS3, target_naj_VHT80_MCS4, target_naj_VHT80_MCS5, \
    target_naj_VHT80_MCS6, target_naj_VHT80_MCS7, target_naj_VHT80_MCS8, target_naj_VHT80_MCS9, \
    target_naj_VHT160_MCS0, target_naj_VHT160_MCS1, target_naj_VHT160_MCS2, target_naj_VHT160_MCS3, \
    target_naj_VHT160_MCS4, target_naj_VHT160_MCS5, target_naj_VHT160_MCS6, target_naj_VHT160_MCS7, \
    target_naj_VHT160_MCS8, target_naj_VHT160_MCS9, target_naj_HE20_MCS0, target_naj_HE20_MCS1, target_naj_HE20_MCS2, \
    target_naj_HE20_MCS3, target_naj_HE20_MCS4, target_naj_HE20_MCS5, \
    target_naj_HE20_MCS6, target_naj_HE20_MCS7, target_naj_HE20_MCS8, target_naj_HE20_MCS9, target_naj_HE20_MCS10, \
    target_naj_HE20_MCS11, target_naj_HE40_MCS0, target_naj_HE40_MCS1, target_naj_HE40_MCS2, target_naj_HE40_MCS3, \
    target_naj_HE40_MCS4, target_naj_HE40_MCS5, target_naj_HE40_MCS6, target_naj_HE40_MCS7, target_naj_HE40_MCS8, \
    target_naj_HE40_MCS9, target_naj_HE40_MCS10, target_naj_HE40_MCS11, target_naj_HE80_MCS0, target_naj_HE80_MCS1, \
    target_naj_HE80_MCS2, target_naj_HE80_MCS3, target_naj_HE80_MCS4, target_naj_HE80_MCS5, target_naj_HE80_MCS6, \
    target_naj_HE80_MCS7, target_naj_HE80_MCS8, target_naj_HE80_MCS9, target_naj_HE80_MCS10, target_naj_HE80_MCS11, \
    target_naj_HE160_MCS0, target_naj_HE160_MCS1, target_naj_HE160_MCS2, target_naj_HE160_MCS3, target_naj_HE160_MCS4, \
    target_naj_HE160_MCS5, target_naj_HE160_MCS6, target_naj_HE160_MCS7, target_naj_HE160_MCS8, target_naj_HE160_MCS9, \
    target_naj_HE160_MCS10, target_naj_HE160_MCS11 = [None] * 115

# report lable
gen_tx_report = gen_txmax_report = gen_rx_report = gen_rxdynamic_report = gen_aj_report = gen_naj_report = \
    gen_txmimo_report = 1

# 缓存的函数
@st.cache_data
def cached_function():
    return "This is cached data"

if __name__ == '__main__':
    init(autoreset=True)

    st.title('FWA Wi-Fi AUTOMATION TEST')
    st.title('FWA Wi-Fi 自动化测试')
    # st.write('FWA Wi-Fi相关测试自动化')
    st.subheader('FWA Wi-Fi MTK平台射频指标自动化测试')

    uploaded_file = st.file_uploader("选择一个测试脚本")
    if uploaded_file is not None:
        st.cache_data.clear()
        # floder
        logger.info('检测并生成测试结果文件夹Result')
        directory_r = os.path.exists(r'./Result')
        if directory_r is False:
            os.makedirs('Result')
        logger.info('检测并生成测试日志文件夹log')
        directory_l = os.path.exists(r'./log')
        if directory_l is False:
            os.makedirs('log')
        
        # Number = st.text_input('请输入SN')
        # sn = 'SN_' + Number
        # st.write(sn)
        sn = now_time
        st.write(sn)

        # try:
        #     filename = sys.argv[2]
        # except:
        #     filename = 'TEST_FLOW.txt'

        # connect equipments and dut
        st.write('IQ Connecting...')
        try:
            iq_wanted = IQxel(IQ_IP)
        except Exception as err:
            logger.info(err)
            iq_wanted = None
            logger.info(Fore.RED + 'IQ connect fail!' + Style.RESET_ALL)
            st.error(err)
            exit(1)
        else:
            mw_iq = iq_wanted.read_idn
            iq_wanted.set_pathloss(PATHLOSS_WANGTED)
            logger.info('IQ connected!')
            st.write('IQ Connected!')
        # try:
        #     iq_interfere = IQxel(IQ_IP_INTERFERE)
        # except Exception as err:
        #     logger.info(err)
        #     iq_interfere = None
        #     logger.info(Fore.RED + 'INTERFERE IQ connect fail!' + Style.RESET_ALL)
        #     exit(1)
        # else:
        #     mw_iq_inter = iq_interfere.read_idn
        #     iq_interfere.set_pathloss(PATHLOSS_INTERFERE)
        #     logger.info('INTERFERE IQ connected!')

        st.write('DUT Connecting…')
        try:
            dt = DUT()
        except Exception as err:
            logger.info(Fore.RED + 'DUT Open fail!' + Style.RESET_ALL)
            st.error(err)
            exit(1)
            dt = None
        else:
            logger.info('DUT connected!')
            st.write('DUT Connected!')
            dt.debug_log()
            dt.ate_start()
            time.sleep(5)
        
        # iFEM just need to do channel power offset calibration
        # agree_cali_cvt = st.button('CVT CALIBRATION')
        # time.sleep(5)
        # if agree_cali_cvt:
        #     st.write('CVT Calibration...')
        #     CVT_Cali()
        #     st.write('CVT Calibration Done')
        # else:
        #     st.write('DO NOT CALIBRATION CVT')


        agree_cali_power = st.button('POWER CALIBRATION')
        time.sleep(5)
        if agree_cali_power:
            st.write('Power Calibration...')
            calibration()
            st.write('Power Calibration Done')
        else:
            st.write('DO NOT CALIBRATION POWER')

        # agree_tssi_cali = st.checkbox('是否进行TSSI校准')
        # if agree_tssi_cali:    
        #     TSSI_Cali

        # # TEST FLOW
        # filename = 'TEST_FLOW.txt'
        content = uploaded_file.read().decode('utf-8')  # 读取并解码为 UTF-8
        # st.write(content)
        lines = content.splitlines()
        total_rows = len(lines)
        st.write('Testing...')
        progress = st.progress(0)
        pg = 0
        log_area = st.empty()
        log_text = ''
        # table show
        if 'data' not in st.session_state:
            st.session_state.data = pd.DataFrame(columns=['Freqency','Rate','Chain','Target_Power','Measure_Power','Power_Accuracy','EVM','EVM_limit','Symbol_Error_Clock','PPM_limit','LO_Leakage','LO_limit','Mask','Mask_limit','Result'])
        placeholder = st.empty()

        for line in lines:
            # logger.info(len(line))
            # st.write(line)
            progress.progress((pg +1)/total_rows)
            pg = pg + 1
            if len(line) < 3 or line.startswith('//') or line.startswith('#') or line.isspace():
                continue
            else:
                log_text += f'{line}\n'
                log_area.code(log_text,language='python')
                line = line.strip()
                line = line.split()
                # logger.info(line)
                # logger.info('Channel:',line[1],'Rate:',line[2],'Chain:',line[3])
                item = line[0]
                item = re.sub('IQ_WIFI_TEST_', '', item)
                logger.debug(item)
                channel = line[1]
                rate = line[2]
                logger.debug(rate)
                chain = line[3]
                if item == 'RX':
                    start = int(line[4])
                    stop = int(line[5])
                # mode,bw,rates
                if rate == '1M' or rate == '2M' or rate == '5.5M' or rate == '11M':
                    mode = '11b'
                    bw = '20'
                    rates = re.sub('M', '', rate)
                    logger.debug(rates)
                    rates = re.sub('\.', '_', rates)
                    logger.debug(rates)
                    per_spec = 0.08
                elif rate == '6M' or rate == '9M' or rate == '12M' or rate == '18M' \
                        or rate == '24M' or rate == '36M' or rate == '48M' or rate == '54M':
                    if int(channel) < 5000:
                        mode = '11g'
                    else:
                        mode = '11a'
                    bw = '20'
                    rates = re.sub('M', '', rate)
                    per_spec = 0.1
                elif rate == 'HT20-MCS0' or rate == 'HT20-MCS1' or rate == 'HT20-MCS2' or rate == 'HT20-MCS3' \
                        or rate == 'HT20-MCS4' or rate == 'HT20-MCS5' or rate == 'HT20-MCS6' or rate == 'HT20-MCS7':
                    mode = '11n'
                    bw = '20'
                    rates = re.sub('HT20-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'HT40-MCS0' or rate == 'HT40-MCS1' or rate == 'HT40-MCS2' or rate == 'HT40-MCS3' \
                        or rate == 'HT40-MCS4' or rate == 'HT40-MCS5' or rate == 'HT40-MCS6' or rate == 'HT40-MCS7':
                    mode = '11n'
                    bw = '40'
                    rates = re.sub('HT40-MCS', '', rate)
                    per_spec = 0.1
                    # channel = int(channel) - 10
                elif rate == 'VHT20-MCS0' or rate == 'VHT20-MCS1' or rate == 'VHT20-MCS2' or rate == 'VHT20-MCS3' \
                        or rate == 'VHT20-MCS4' or rate == 'VHT20-MCS5' or rate == 'VHT20-MCS6' or rate == 'VHT20-MCS7' or \
                        rate == 'VHT20-MCS8':
                    mode = '11ac'
                    bw = '20'
                    rates = re.sub('VHT20-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'VHT40-MCS0' or rate == 'VHT40-MCS1' or rate == 'VHT40-MCS2' or rate == 'VHT40-MCS3' \
                        or rate == 'VHT40-MCS4' or rate == 'VHT40-MCS5' or rate == 'VHT40-MCS6' or rate == 'VHT40-MCS7' or \
                        rate == 'VHT40-MCS8' or rate == 'VHT40-MCS9':
                    mode = '11ac'
                    bw = '40'
                    rates = re.sub('VHT40-MCS', '', rate)
                    per_spec = 0.1
                    # channel = int(channel) - 10
                elif rate == 'VHT80-MCS0' or rate == 'VHT80-MCS1' or rate == 'VHT80-MCS2' or rate == 'VHT80-MCS3' \
                        or rate == 'VHT80-MCS4' or rate == 'VHT80-MCS5' or rate == 'VHT80-MCS6' or rate == 'VHT80-MCS7' or \
                        rate == 'VHT80-MCS8' or rate == 'VHT80-MCS9':
                    mode = '11ac'
                    bw = '80'
                    rates = re.sub('VHT80-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'VHT160-MCS0' or rate == 'VHT160-MCS1' or rate == 'VHT160-MCS2' or rate == 'VHT160-MCS3' \
                        or rate == 'VHT160-MCS4' or rate == 'VHT160-MCS5' or rate == 'VHT160-MCS6' or rate == 'VHT160-MCS7' or \
                        rate == 'VHT160-MCS8' or rate == 'VHT160-MCS9':
                    mode = '11ac'
                    bw = '160'
                    rates = re.sub('VHT160-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'HE20-MCS0' or rate == 'HE20-MCS1' or rate == 'HE20-MCS2' or rate == 'HE20-MCS3' \
                        or rate == 'HE20-MCS4' or rate == 'HE20-MCS5' or rate == 'HE20-MCS6' or rate == 'HE20-MCS7' or \
                        rate == 'HE20-MCS8' or rate == 'HE20-MCS9' or rate == 'HE20-MCS10' or rate == 'HE20-MCS11':
                    mode = '11ax'
                    bw = '20'
                    rates = re.sub('HE20-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'HE40-MCS0' or rate == 'HE40-MCS1' or rate == 'HE40-MCS2' or rate == 'HE40-MCS3' \
                        or rate == 'HE40-MCS4' or rate == 'HE40-MCS5' or rate == 'HE40-MCS6' or rate == 'HE40-MCS7' or \
                        rate == 'HE40-MCS8' or rate == 'HE40-MCS9' or rate == 'HE40-MCS10' or rate == 'HE40-MCS11':
                    mode = '11ax'
                    bw = '40'
                    rates = re.sub('HE40-MCS', '', rate)
                    per_spec = 0.1
                    # channel = int(channel) - 10
                elif rate == 'HE80-MCS0' or rate == 'HE80-MCS1' or rate == 'HE80-MCS2' or rate == 'HE80-MCS3' \
                        or rate == 'HE80-MCS4' or rate == 'HE80-MCS5' or rate == 'HE80-MCS6' or rate == 'HE80-MCS7' or \
                        rate == 'HE80-MCS8' or rate == 'HE80-MCS9' or rate == 'HE80-MCS10' or rate == 'HE80-MCS11':
                    mode = '11ax'
                    bw = '80'
                    rates = re.sub('HE80-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'HE160-MCS0' or rate == 'HE160-MCS1' or rate == 'HE160-MCS2' or rate == 'HE160-MCS3' \
                        or rate == 'HE160-MCS4' or rate == 'HE160-MCS5' or rate == 'HE160-MCS6' or rate == 'HE160-MCS7' or \
                        rate == 'HE160-MCS8' or rate == 'HE160-MCS9' or rate == 'HE160-MCS10' or rate == 'HE160-MCS11':
                    mode = '11ax'
                    bw = '160'
                    rates = re.sub('HE160-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'EHT20-MCS0' or rate == 'EHT20-MCS1' or rate == 'EHT20-MCS2' or rate == 'EHT20-MCS3' \
                        or rate == 'EHT20-MCS4' or rate == 'EHT20-MCS5' or rate == 'EHT20-MCS6' or rate == 'EHT20-MCS7' or \
                        rate == 'EHT20-MCS8' or rate == 'EHT20-MCS9' or rate == 'EHT20-MCS10' or \
                        rate == 'EHT20-MCS11' or rate == 'EHT20-MCS12' or rate == 'EHT20-MCS13':
                    mode = '11be'
                    bw = '20'
                    rates = re.sub('EHT20-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'EHT40-MCS0' or rate == 'EHT40-MCS1' or rate == 'EHT40-MCS2' or rate == 'EHT40-MCS3' \
                        or rate == 'EHT40-MCS4' or rate == 'EHT40-MCS5' or rate == 'EHT40-MCS6' or rate == 'EHT40-MCS7' or \
                        rate == 'EHT40-MCS8' or rate == 'EHT40-MCS9' or rate == 'EHT40-MCS10' or rate == 'EHT40-MCS11' or \
                        rate == 'EHT40-MCS12' or rate == 'EHT40-MCS13':
                    mode = '11be'
                    bw = '40'
                    rates = re.sub('EHT40-MCS', '', rate)
                    per_spec = 0.1
                    # channel = int(channel) - 10
                elif rate == 'EHT80-MCS0' or rate == 'EHT80-MCS1' or rate == 'EHT80-MCS2' or rate == 'EHT80-MCS3' \
                        or rate == 'EHT80-MCS4' or rate == 'EHT80-MCS5' or rate == 'EHT80-MCS6' or rate == 'EHT80-MCS7' or \
                        rate == 'EHT80-MCS8' or rate == 'EHT80-MCS9' or rate == 'EHT80-MCS10' or rate == 'EHT80-MCS11' or \
                        rate == 'EHT80-MCS12' or rate == 'EHT80-MCS13':
                    mode = '11be'
                    bw = '80'
                    rates = re.sub('EHT80-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'EHT160-MCS0' or rate == 'EHT160-MCS1' or rate == 'EHT160-MCS2' or rate == 'EHT160-MCS3' \
                        or rate == 'EHT160-MCS4' or rate == 'EHT160-MCS5' or rate == 'EHT160-MCS6' or rate == 'EHT160-MCS7' or \
                        rate == 'EHT160-MCS8' or rate == 'EHT160-MCS9' or rate == 'EHT160-MCS10' or rate == 'EHT160-MCS11' or \
                        rate == 'EHT160-MCS12' or rate == 'EHT160-MCS13':
                    mode = '11be'
                    bw = '160'
                    rates = re.sub('EHT160-MCS', '', rate)
                    per_spec = 0.1
                elif rate == 'EHT320-MCS0' or rate == 'EHT320-MCS1' or rate == 'EHT320-MCS2' or rate == 'EHT320-MCS3' \
                        or rate == 'EHT320-MCS4' or rate == 'EHT320-MCS5' or rate == 'EHT320-MCS6' or rate == 'EHT320-MCS7' or \
                        rate == 'EHT320-MCS8' or rate == 'EHT320-MCS9' or rate == 'EHT320-MCS10' or rate == 'EHT320-MCS11' or \
                        rate == 'EHT320-MCS12' or rate == 'EHT320-MCS13':
                    mode = '11be'
                    bw = '320'
                    rates = re.sub('EHT320-MCS', '', rate)
                    per_spec = 0.1
                # chain
                chain = re.sub('CHAIN', '', chain)
                path = chain
                # set chain pathloss
                # print(type(chain),chain)

                if int(channel) < 5000:
                    # INIT SPEC
                    # 2.4g

                    spec_file_2g = load_workbook('./spec_2g.xlsx')
                    # logger.info(spec_file.sheetnames)
                    sheet_2g = spec_file_2g['Sheet1']
                    rows_2g = []
                    ratelist_2g = ['1M', '2M', '5_5M', '11M', '6M', '9M', '12M', '18M', '24M', '36M', '48M', '54M',
                                'HT20_MCS0', 'HT20_MCS1', 'HT20_MCS2', 'HT20_MCS3', 'HT20_MCS4', 'HT20_MCS5',
                                'HT20_MCS6', 'HT20_MCS7', 'HT40_MCS0', 'HT40_MCS1', 'HT40_MCS2', 'HT40_MCS3',
                                'HT40_MCS4', 'HT40_MCS5', 'HT40_MCS6', 'HT40_MCS7', 'VHT20_MCS0', 'VHT20_MCS1',
                                'VHT20_MCS2', 'VHT20_MCS3', 'VHT20_MCS4', 'VHT20_MCS5', 'VHT20_MCS6', 'VHT20_MCS7',
                                'VHT20_MCS8', 'VHT40_MCS0', 'VHT40_MCS1', 'VHT40_MCS2', 'VHT40_MCS3', 'VHT40_MCS4',
                                'VHT40_MCS5', 'VHT40_MCS6', 'VHT40_MCS7', 'VHT40_MCS8', 'VHT40_MCS9', 'HE20_MCS0',
                                'HE20_MCS1', 'HE20_MCS2', 'HE20_MCS3', 'HE20_MCS4', 'HE20_MCS5', 'HE20_MCS6',
                                'HE20_MCS7', 'HE20_MCS8', 'HE20_MCS9', 'HE20_MCS10', 'HE20_MCS11', 'HE40_MCS0',
                                'HE40_MCS1', 'HE40_MCS2', 'HE40_MCS3', 'HE40_MCS4', 'HE40_MCS5', 'HE40_MCS6',
                                'HE40_MCS7', 'HE40_MCS8', 'HE40_MCS9', 'HE40_MCS10', 'HE40_MCS11', 'EHT20_MCS0',
                                'EHT20_MCS1', 'EHT20_MCS2', 'EHT20_MCS3', 'EHT20_MCS4', 'EHT20_MCS5', 'EHT20_MCS6',
                                'EHT20_MCS7', 'EHT20_MCS8', 'EHT20_MCS9', 'EHT20_MCS10', 'EHT20_MCS11', 'EHT20_MCS12',
                                'EHT20_MCS13','EHT40_MCS0', 'EHT40_MCS1', 'EHT40_MCS2', 'EHT40_MCS3', 'EHT40_MCS4', 
                                'EHT40_MCS5', 'EHT40_MCS6', 'EHT40_MCS7', 'EHT40_MCS8', 'EHT40_MCS9', 'EHT40_MCS10', 
                                'EHT40_MCS11', 'EHT40_MCS12', 'EHT40_MCS13']

                    for row_2g in sheet_2g:
                        rows_2g.append(row_2g)
                        # logger.info(rows)
                    for r in range(sheet_2g.max_row):
                        for c in range(sheet_2g.max_column):
                            # logger.info(rows[r][c].value)
                            rows_2g[r][c].value = str(rows_2g[r][c].value).strip()
                            rs = r + 1
                            cs = c + 1
                            if rows_2g[r][c].value == 'POWER_ACCURACY':
                                spec_pwr = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'Power_Gain_Index':
                                gain_24 = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'EVM_MARGIN':
                                evm_margin = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'Symbol_Clock_Error':
                                spec_symbol_clock_error = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'XCAP':
                                xcap = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'LO_Leakage':
                                spec_lo_leakage = -abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'MASK':
                                spec_mask = abs(rows_2g[r][cs].value)
                            elif rows_2g[r][c].value == 'OBW_20M':
                                spec_obw_20M = rows_2g[r][cs].value
                            elif rows_2g[r][c].value == 'OBW_40M':
                                spec_obw_40M = rows_2g[r][cs].value
                            for x in ratelist_2g:
                                if rows_2g[r][c].value == x + '_power':
                                    exec('target_pwr_%s=%d' %
                                        (x, rows_2g[rs][c].value))
                                    break
                            for i in ratelist_2g:
                                if rows_2g[r][c].value == i + '_EVM':
                                    exec('target_EVM_%s=%d' %
                                        (i, rows_2g[rs][c].value))
                                    break
                            for j in ratelist_2g:
                                if rows_2g[r][c].value == j + '_sens':
                                    exec('target_sens_%s=%d' %
                                        (j, rows_2g[rs][c].value))
                                    break
                            for y in ratelist_2g:
                                if rows_2g[r][c].value == y + '_aj':
                                    exec('target_aj_%s=%d' %
                                        (y, rows_2g[rs][c].value))
                                    break
                            for k in ratelist_2g:
                                if rows_2g[r][c].value == k + '_naj':
                                    exec('target_naj_%s=%d' %
                                        (k, rows_2g[rs][c].value))
                                    break
                            for l in ratelist_2g:
                                if rows_2g[r][c].value == l + '_MAX':
                                    exec('target_MAX_%s=%d' %
                                        (l, rows_2g[rs][c].value))
                                    break
                            spec_obw_80M = spec_obw_160M = spec_obw_320M = None
                elif int(channel) > 5000 and int(channel) < 5850:
                    # 5g
                    spec_file_5g = load_workbook('./spec_5g.xlsx')
                    # logger.info(spec_file.sheetnames)
                    sheet_5g = spec_file_5g['Sheet1']
                    rows_5g = []
                    ratelist_5g = ['6M', '9M', '12M', '18M', '24M', '36M', '48M', '54M', 'HT20_MCS0', 'HT20_MCS1',
                                'HT20_MCS2', 'HT20_MCS3', 'HT20_MCS4', 'HT20_MCS5', 'HT20_MCS6', 'HT20_MCS7',
                                'HT40_MCS0', 'HT40_MCS1', 'HT40_MCS2', 'HT40_MCS3', 'HT40_MCS4', 'HT40_MCS5',
                                'HT40_MCS6', 'HT40_MCS7', 'VHT20_MCS0', 'VHT20_MCS1', 'VHT20_MCS2', 'VHT20_MCS3',
                                'VHT20_MCS4', 'VHT20_MCS5', 'VHT20_MCS6', 'VHT20_MCS7', 'VHT20_MCS8', 'VHT40_MCS0',
                                'VHT40_MCS1', 'VHT40_MCS2', 'VHT40_MCS3', 'VHT40_MCS4', 'VHT40_MCS5', 'VHT40_MCS6',
                                'VHT40_MCS7', 'VHT40_MCS8', 'VHT40_MCS9', 'VHT80_MCS0', 'VHT80_MCS1', 'VHT80_MCS2',
                                'VHT80_MCS3', 'VHT80_MCS4', 'VHT80_MCS5', 'VHT80_MCS6', 'VHT80_MCS7', 'VHT80_MCS8',
                                'VHT80_MCS9', 'VHT160_MCS0', 'VHT160_MCS1', 'VHT160_MCS2',
                                'VHT160_MCS3', 'VHT160_MCS4', 'VHT160_MCS5', 'VHT160_MCS6', 'VHT160_MCS7', 'VHT160_MCS8',
                                'VHT160_MCS9', 'HE20_MCS0', 'HE20_MCS1', 'HE20_MCS2', 'HE20_MCS3', 'HE20_MCS4',
                                'HE20_MCS5', 'HE20_MCS6', 'HE20_MCS7', 'HE20_MCS8', 'HE20_MCS9', 'HE20_MCS10',
                                'HE20_MCS11', 'HE40_MCS0', 'HE40_MCS1', 'HE40_MCS2', 'HE40_MCS3', 'HE40_MCS4',
                                'HE40_MCS5', 'HE40_MCS6', 'HE40_MCS7', 'HE40_MCS8', 'HE40_MCS9', 'HE40_MCS10',
                                'HE40_MCS11', 'HE80_MCS0', 'HE80_MCS1', 'HE80_MCS2', 'HE80_MCS3', 'HE80_MCS4',
                                'HE80_MCS5', 'HE80_MCS6', 'HE80_MCS7', 'HE80_MCS8', 'HE80_MCS9', 'HE80_MCS10',
                                'HE80_MCS11', 'HE160_MCS0', 'HE160_MCS1', 'HE160_MCS2', 'HE160_MCS3', 'HE160_MCS4',
                                'HE160_MCS5', 'HE160_MCS6', 'HE160_MCS7', 'HE160_MCS8', 'HE160_MCS9', 'HE160_MCS10',
                                'HE160_MCS11','EHT20_MCS0',
                                'EHT20_MCS1', 'EHT20_MCS2', 'EHT20_MCS3', 'EHT20_MCS4', 'EHT20_MCS5', 'EHT20_MCS6',
                                'EHT20_MCS7', 'EHT20_MCS8', 'EHT20_MCS9', 'EHT20_MCS10', 'EHT20_MCS11', 'EHT20_MCS12',
                                'EHT20_MCS13','EHT40_MCS0', 'EHT40_MCS1', 'EHT40_MCS2', 'EHT40_MCS3', 'EHT40_MCS4', 
                                'EHT40_MCS5', 'EHT40_MCS6', 'EHT40_MCS7', 'EHT40_MCS8', 'EHT40_MCS9', 'EHT40_MCS10', 
                                'EHT40_MCS11', 'EHT40_MCS12', 'EHT40_MCS13','EHT80_MCS0', 'EHT80_MCS1', 'EHT80_MCS2', 'EHT80_MCS3', 'EHT80_MCS4',
                                'EHT80_MCS5', 'EHT80_MCS6', 'EHT80_MCS7', 'EHT80_MCS8', 'EHT80_MCS9', 'EHT80_MCS10',
                                'EHT80_MCS11', 'EHT80_MCS12','EHT80_MCS13','EHT160_MCS0', 'EHT160_MCS1', 'EHT160_MCS2', 'EHT160_MCS3', 'EHT160_MCS4',
                                'EHT160_MCS5', 'EHT160_MCS6', 'EHT160_MCS7', 'EHT160_MCS8', 'EHT160_MCS9', 'EHT160_MCS10',
                                'EHT160_MCS11', 'EHT160_MCS12', 'EHT160_MCS13']
                    for row_5g in sheet_5g:
                        rows_5g.append(row_5g)
                        # logger.info(rows)
                    for rr in range(sheet_5g.max_row):
                        for cc in range(sheet_5g.max_column):
                            # logger.info(rows[r][c].value)
                            rows_5g[rr][cc].value = str(
                                rows_5g[rr][cc].value).strip()
                            rrs = rr + 1
                            ccs = cc + 1
                            if rows_5g[rr][cc].value == 'POWER_ACCURACY':
                                spec_pwr = abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'Power_Gain_Index':
                                gain_5 = abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'EVM_MARGIN':
                                evm_margin = abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'Symbol_Clock_Error':
                                spec_symbol_clock_error = abs(
                                    rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'XCAP':
                                xcap = abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'LO_Leakage':
                                spec_lo_leakage = -abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'MASK':
                                spec_mask = abs(rows_5g[rr][ccs].value)
                            elif rows_5g[rr][cc].value == 'OBW_20M':
                                spec_obw_20M = rows_5g[rr][ccs].value
                            elif rows_5g[rr][cc].value == 'OBW_40M':
                                spec_obw_40M = rows_5g[rr][ccs].value
                            elif rows_5g[rr][cc].value == 'OBW_80M':
                                spec_obw_80M = rows_5g[rr][ccs].value
                            elif rows_5g[rr][cc].value == 'OBW_160M':
                                spec_obw_160M = rows_5g[rr][ccs].value
                            for xx in ratelist_5g:
                                if rows_5g[rr][cc].value == xx + '_power':
                                    exec('target_pwr_%s=%d' %
                                        (xx, rows_5g[rrs][cc].value))
                                    break
                            for ii in ratelist_5g:
                                if rows_5g[rr][cc].value == ii + '_EVM':
                                    exec('target_EVM_%s=%d' %
                                        (ii, rows_5g[rrs][cc].value))
                                    break
                            for jj in ratelist_5g:
                                if rows_5g[rr][cc].value == jj + '_sens':
                                    exec('target_sens_%s=%d' %
                                        (jj, rows_5g[rrs][cc].value))
                                    break
                            for yy in ratelist_5g:
                                if rows_5g[rr][cc].value == yy + '_aj':
                                    exec('target_aj_%s=%d' %
                                        (yy, rows_5g[rrs][cc].value))
                                    break
                            for kk in ratelist_5g:
                                if rows_5g[rr][cc].value == kk + '_naj':
                                    exec('target_naj_%s=%d' %
                                        (kk, rows_5g[rrs][cc].value))
                                    break
                            for ll in ratelist_5g:
                                if rows_5g[rr][cc].value == ll + '_MAX':
                                    exec('target_MAX_%s=%d' %
                                        (ll, rows_5g[rrs][cc].value))
                                    break
                elif int(channel) > 5850 and int(channel) < 7200:
                    # 6g
                    spec_file_6g = load_workbook('./spec_6g.xlsx')
                    # logger.info(spec_file.sheetnames)
                    sheet_6g = spec_file_6g['Sheet1']
                    rows_6g = []
                    ratelist_6g = ['6M', '9M', '12M', '18M', '24M', '36M', '48M', '54M', 'HT20_MCS0', 'HT20_MCS1',
                                'HT20_MCS2', 'HT20_MCS3', 'HT20_MCS4', 'HT20_MCS5', 'HT20_MCS6', 'HT20_MCS7',
                                'HT40_MCS0', 'HT40_MCS1', 'HT40_MCS2', 'HT40_MCS3', 'HT40_MCS4', 'HT40_MCS5',
                                'HT40_MCS6', 'HT40_MCS7', 'VHT20_MCS0', 'VHT20_MCS1', 'VHT20_MCS2', 'VHT20_MCS3',
                                'VHT20_MCS4', 'VHT20_MCS5', 'VHT20_MCS6', 'VHT20_MCS7', 'VHT20_MCS8', 'VHT40_MCS0',
                                'VHT40_MCS1', 'VHT40_MCS2', 'VHT40_MCS3', 'VHT40_MCS4', 'VHT40_MCS5', 'VHT40_MCS6',
                                'VHT40_MCS7', 'VHT40_MCS8', 'VHT40_MCS9', 'VHT80_MCS0', 'VHT80_MCS1', 'VHT80_MCS2',
                                'VHT80_MCS3', 'VHT80_MCS4', 'VHT80_MCS5', 'VHT80_MCS6', 'VHT80_MCS7', 'VHT80_MCS8',
                                'VHT80_MCS9', 'VHT160_MCS0', 'VHT160_MCS1', 'VHT160_MCS2',
                                'VHT160_MCS3', 'VHT160_MCS4', 'VHT160_MCS5', 'VHT160_MCS6', 'VHT160_MCS7', 'VHT160_MCS8',
                                'VHT160_MCS9', 'HE20_MCS0', 'HE20_MCS1', 'HE20_MCS2', 'HE20_MCS3', 'HE20_MCS4',
                                'HE20_MCS5', 'HE20_MCS6', 'HE20_MCS7', 'HE20_MCS8', 'HE20_MCS9', 'HE20_MCS10',
                                'HE20_MCS11', 'HE40_MCS0', 'HE40_MCS1', 'HE40_MCS2', 'HE40_MCS3', 'HE40_MCS4',
                                'HE40_MCS5', 'HE40_MCS6', 'HE40_MCS7', 'HE40_MCS8', 'HE40_MCS9', 'HE40_MCS10',
                                'HE40_MCS11', 'HE80_MCS0', 'HE80_MCS1', 'HE80_MCS2', 'HE80_MCS3', 'HE80_MCS4',
                                'HE80_MCS5', 'HE80_MCS6', 'HE80_MCS7', 'HE80_MCS8', 'HE80_MCS9', 'HE80_MCS10',
                                'HE80_MCS11', 'HE160_MCS0', 'HE160_MCS1', 'HE160_MCS2', 'HE160_MCS3', 'HE160_MCS4',
                                'HE160_MCS5', 'HE160_MCS6', 'HE160_MCS7', 'HE160_MCS8', 'HE160_MCS9', 'HE160_MCS10',
                                'HE160_MCS11','EHT20_MCS0',
                                'EHT20_MCS1', 'EHT20_MCS2', 'EHT20_MCS3', 'EHT20_MCS4', 'EHT20_MCS5', 'EHT20_MCS6',
                                'EHT20_MCS7', 'EHT20_MCS8', 'EHT20_MCS9', 'EHT20_MCS10', 'EHT20_MCS11', 'EHT20_MCS12',
                                'EHT20_MCS13','EHT40_MCS0', 'EHT40_MCS1', 'EHT40_MCS2', 'EHT40_MCS3', 'EHT40_MCS4', 
                                'EHT40_MCS5', 'EHT40_MCS6', 'EHT40_MCS7', 'EHT40_MCS8', 'EHT40_MCS9', 'EHT40_MCS10', 
                                'EHT40_MCS11', 'EHT40_MCS12', 'EHT40_MCS13','EHT80_MCS0', 'EHT80_MCS1', 'EHT80_MCS2', 'EHT80_MCS3', 'EHT80_MCS4',
                                'EHT80_MCS5', 'EHT80_MCS6', 'EHT80_MCS7', 'EHT80_MCS8', 'EHT80_MCS9', 'EHT80_MCS10',
                                'EHT80_MCS11', 'EHT80_MCS12','EHT80_MCS13','EHT160_MCS0', 'EHT160_MCS1', 'EHT160_MCS2', 'EHT160_MCS3', 'EHT160_MCS4',
                                'EHT160_MCS5', 'EHT160_MCS6', 'EHT160_MCS7', 'EHT160_MCS8', 'EHT160_MCS9', 'EHT160_MCS10',
                                'EHT160_MCS11', 'EHT160_MCS12', 'EHT160_MCS13','EHT320_MCS0', 'EHT320_MCS1', 'EHT320_MCS2', 'EHT320_MCS3', 'EHT320_MCS4',
                                'EHT320_MCS5', 'EHT320_MCS6', 'EHT320_MCS7', 'EHT320_MCS8', 'EHT320_MCS9', 'EHT320_MCS10',
                                'EHT320_MCS11', 'EHT320_MCS12', 'EHT320_MCS13']
                    for row_6g in sheet_6g:
                        rows_6g.append(row_6g)
                        # logger.info(rows)
                    for rr in range(sheet_6g.max_row):
                        for cc in range(sheet_6g.max_column):
                            # logger.info(rows[r][c].value)
                            rows_6g[rr][cc].value = str(
                                rows_6g[rr][cc].value).strip()
                            rrs = rr + 1
                            ccs = cc + 1
                            if rows_6g[rr][cc].value == 'POWER_ACCURACY':
                                spec_pwr = abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'Power_Gain_Index':
                                gain_6 = abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'EVM_MARGIN':
                                evm_margin = abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'Symbol_Clock_Error':
                                spec_symbol_clock_error = abs(
                                    rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'XCAP':
                                xcap = abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'LO_Leakage':
                                spec_lo_leakage = -abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'MASK':
                                spec_mask = abs(rows_6g[rr][ccs].value)
                            elif rows_6g[rr][cc].value == 'OBW_20M':
                                spec_obw_20M = rows_6g[rr][ccs].value
                            elif rows_6g[rr][cc].value == 'OBW_40M':
                                spec_obw_40M = rows_6g[rr][ccs].value
                            elif rows_6g[rr][cc].value == 'OBW_80M':
                                spec_obw_80M = rows_6g[rr][ccs].value
                            elif rows_6g[rr][cc].value == 'OBW_160M':
                                spec_obw_160M = rows_6g[rr][ccs].value
                            elif rows_6g[rr][cc].value == 'OBW_320M':
                                spec_obw_320M = rows_6g[rr][ccs].value
                            for xx in ratelist_6g:
                                if rows_6g[rr][cc].value == xx + '_power':
                                    exec('target_pwr_%s=%d' %
                                        (xx, rows_6g[rrs][cc].value))
                                    break
                            for ii in ratelist_6g:
                                if rows_6g[rr][cc].value == ii + '_EVM':
                                    exec('target_EVM_%s=%d' %
                                        (ii, rows_6g[rrs][cc].value))
                                    break
                            for jj in ratelist_6g:
                                if rows_6g[rr][cc].value == jj + '_sens':
                                    exec('target_sens_%s=%d' %
                                        (jj, rows_6g[rrs][cc].value))
                                    break
                            for yy in ratelist_6g:
                                if rows_6g[rr][cc].value == yy + '_aj':
                                    exec('target_aj_%s=%d' %
                                        (yy, rows_6g[rrs][cc].value))
                                    break
                            for kk in ratelist_6g:
                                if rows_6g[rr][cc].value == kk + '_naj':
                                    exec('target_naj_%s=%d' %
                                        (kk, rows_6g[rrs][cc].value))
                                    break
                            for ll in ratelist_6g:
                                if rows_6g[rr][cc].value == ll + '_MAX':
                                    exec('target_MAX_%s=%d' %
                                        (ll, rows_6g[rrs][cc].value))
                                    break
                logger.info(
                    '*************************************************************')
                logger.info('Mode: ' + mode + ' Channel: ' + channel +
                            ' BW: ' + bw + ' Rate: ' + rate + ' Chain: ' + chain)
                logger.debug(rates)
                if iq_wanted is not None:
                    iq_wanted.use_pathloss(mw_iq, chain)
                    logger.debug('Set pathloss')
                # if iq_interfere is not None:
                #     iq_interfere.use_pathloss(mw_iq_inter, chain)

                if item == 'TX':
                    if gen_tx_report == 1:
                        # GEN REPORT title
                        tx_result_name = sn + '_' + 'TX_Result' + '_' + now_time + '.csv'
                        with open('./Result/' + tx_result_name, 'w', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow(['FREQ', 'DATA_RATE', 'CHAIN', 'TX_POWER', 'POWER', 'TX_PEAK_POWER', 'LIMIT',
                                            'RESULT', 'EVM', 'LIMIT', 'RESULT', 'FREQ_ERROR', 'LIMIT', 'RESULT',
                                            'LOLEAKAGE', 'LIMIT', 'RESULT', 'OBW', 'LIMIT', 'RESULT',
                                            'MASK', 'LIMIT', 'RESULT', 'FLATNESS', 'LIMIT', 'RESULT',
                                            'RAMPONTIME', 'LIMIT', 'RESULT', 'RAMPOFFTIME', 'LIMIT', 'RESULT'])
                        with open('./log/' + 'log_' + tx_result_name, 'w', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow(['FREQ', 'DATA_RATE', 'CHAIN', 'TX_POWER', 'POWER', 'TX_PEAK_POWER', 'LIMIT',
                                            'RESULT', 'EVM', 'LIMIT', 'RESULT', 'FREQ_ERROR', 'LIMIT', 'RESULT',
                                            'LOLEAKAGE', 'LIMIT', 'RESULT', 'OBW', 'LIMIT', 'RESULT',
                                            'MASK', 'LIMIT', 'RESULT', 'FLATNESS', 'LIMIT', 'RESULT',
                                            'RAMPONTIME', 'LIMIT', 'RESULT', 'RAMPOFFTIME', 'LIMIT', 'RESULT'])
                        gen_tx_report += 1
                    avg_power = peak_power = avg_evm = symbol_clock_error = lo_leakage = obw = mask = flatness = ramp_on_time = ramp_off_time = 0.0
                    adjust_result = result_evm = result_symbol_clock_error = result_lo_leakage = result_mask = \
                        result_flasness = 'Pass'

                    # gain = dt.get_paras()
                    rate_t = re.sub('-', '_', rate)
                    rate_t = re.sub('\.', '_', rate_t)
                    targetpower = eval('target_pwr_' + rate_t)
                    if len(line) > 4:
                        pwr_offset = int(float(line[4]))
                        targetpower = int(targetpower) + pwr_offset/2
                    else:
                        targetpower = int(targetpower)
                    gain = int(targetpower)*2
                    power_accuracy_left = float(targetpower) - float(spec_pwr) + float(accuracy_limit_left)
                    power_accuracy_right = float(targetpower) + float(spec_pwr) - float(accuracy_limit_right)
                    max_power = float(targetpower + spec_pwr)
                    logger.debug('Power accuracy: ' + str(power_accuracy_left) + '|' + str(power_accuracy_right))
                    # logger.debug(power_accuracy_left, power_accuracy_right)
                    spec_evm = eval('target_EVM_' + rate_t)
                    # dut tx enable
                    # dut tx enable
                    dt.tx(channel, mode, rates, bw, chain)
                    if len(line) > 4:
                        dt.adjust_power_ch(channel, chain, pwr_offset)
                    time.sleep(5)
                    # get RESULT
                    iq_wanted.vsa(mw_iq, mode, bw, rates, channel, targetpower)
                    iq_wanted.analysis(mode, rates)
                    avg_power, result_pwr = iq_wanted.get_power('1', targetpower, spec_pwr)
                    peak_power = iq_wanted.get_peak_power('1')
                    avg_evm, result_evm = iq_wanted.get_evm(mode, spec_evm, evm_margin)
                    symbol_clock_error, result_symbol_clock_error = iq_wanted.get_ppm(mode, spec_symbol_clock_error)
                    lo_leakage, result_lo_leakage = iq_wanted.get_lo_leakage(mode, spec_lo_leakage)
                    obw, spec_obw, result_obw = iq_wanted.get_obw(bw, spec_obw_20M, spec_obw_40M, spec_obw_80M, spec_obw_160M, spec_obw_320M)
                    mask, result_mask = iq_wanted.get_mask(spec_mask)
                    flatness, spec_flatness, result_flatness = iq_wanted.get_flatness(mode)
                    ramp_on_time, result_ramp_on_time, ramp_off_time, result_ramp_off_time = iq_wanted.get_ramp_time(mode)
                    if mode == '11b':
                        spec_ramp_on_time = spec_ramp_off_time = 2.0
                    else:
                        spec_ramp_on_time = spec_ramp_off_time = 'NA'
                    if result_pwr == result_evm == result_lo_leakage == result_mask == 'Pass':
                        finnal_result = 'Pass'
                    else:
                        finnal_result = 'Fail'
                    if AUTO_ADJUST_POWER == '1':
                        # if avg_power == 'NA' or result_evm == 'NA':
                        if avg_power == 'NA' or float(avg_power) > 99.000:
                            logger.info(Fore.RED + 'Error!' + Style.RESET_ALL)
                        else:
                            # print(targetpower, spec_pwr, accuracy_limit_left, accuracy_limit_right)
                            max_power = float(targetpower + spec_pwr)
                            delta_power = float(avg_power) - float(targetpower)
                            delta_power = float('{:.3f}'.format(delta_power))
                            logger.debug('Default Measurer Power: ' + str(avg_power))
                            logger.debug('Target Power: ' + str(targetpower))
                            logger.debug('Delta Power: ' + str(delta_power))
                            # power is nomal but some is fail
                            if float(power_accuracy_left) <= float(avg_power) <= float(power_accuracy_right):
                                if result_evm == 'Fail' or result_symbol_clock_error == 'Fail' \
                                        or result_lo_leakage == 'Fail' or result_mask == 'Fail':
                                    logger.info(
                                        Fore.RED + 'TX\'s quality are failed!' + Style.RESET_ALL)
                                else:
                                    logger.info('Get Good Result!')
                            # power is not nomal
                            else:
                                power_counts = 0
                                if delta_power > 0:
                                    tag = 128
                                elif delta_power <= 0:
                                    tag =192
                                logger.debug('Tag:' + str(tag))
                                gain = abs(round(delta_power)) + tag
                                gain = hex(gain)
                                gain = re.sub('0x', '', gain)
                                get_power = []
                                get_delta_power = []
                                c = 1
                                get_power.append(avg_power)
                                logger.debug('Measure Power List: ' + str(get_power))
                                get_delta_power.append(delta_power)
                                logger.debug('Power Deviation List: ' + str(get_delta_power))
                                logger.debug('Adjust Counts:' + str(c))
                                # ADJUST
                                logger.debug('Measure Power: ' + str(avg_power))
                                logger.debug('Power accuracy: ' + str(power_accuracy_left) + '|' + str(power_accuracy_right))
                                while float(avg_power) < power_accuracy_left or float(avg_power) > power_accuracy_right:
                                    logger.debug('L ' + str(power_accuracy_left) + 'T' + str(avg_power) + ' R ' + str(power_accuracy_right))
                                    logger.info(Fore.GREEN + 'Adjust...' + Style.RESET_ALL)
                                    if 99.000 > float(avg_power) > power_accuracy_right:
                                        adj = -1
                                    else:
                                        adj = 1
                                    c = c + 1
                                    logger.debug('NEW VALUE:' + str(gain))
                                    dt.adjust_power(channel, chain, gain)
                                    iq_wanted.vsa(mw_iq, mode, bw,rates, channel, targetpower)
                                    iq_wanted.analysis(mode, rates)
                                    avg_power, result_pwr = iq_wanted.get_power(1, targetpower, spec_pwr)
                                    avg_evm, result_evm = iq_wanted.get_evm(mode, spec_evm, evm_margin)
                                    symbol_clock_error, result_symbol_clock_error = iq_wanted.get_ppm(mode, spec_symbol_clock_error)
                                    lo_leakage, result_lo_leakage = iq_wanted.get_lo_leakage(mode, spec_lo_leakage)
                                    obw, spec_obw, result_obw = iq_wanted.get_obw(bw, spec_obw_20M, spec_obw_40M, spec_obw_80M, spec_obw_160M)
                                    mask, result_mask = iq_wanted.get_mask(spec_mask)
                                    flatness, spec_flatness, result_flatness = iq_wanted.get_flatness(spec_flatness)
                                    ramp_on_time, result_ramp_on_time, ramp_off_time, result_ramp_off_time = iq_wanted.get_ramp_time(mode)
                                    spec_ramp_on_time = spec_ramp_off_time = 2.0
                                    get_power.append(avg_power)
                                    logger.debug('Measurer Power List: ' + str(get_power))
                                    delta_power = float(avg_power) - targetpower
                                    delta_power = float('{:.3f}'.format(delta_power))
                                    avg_power = float(avg_power)
                                    min_adj = float(avg_power) - float(targetpower)
                                    max_adj = float(avg_power) - float(max_power)
                                    get_delta_power.append(delta_power)
                                    logger.debug('Power Deviation List: ' + str(get_delta_power))
                                    logger.debug('Adjust Counts: ' + str(c))
                                    adjust_status = get_delta_power[c - 1] - get_delta_power[c - 2]
                                    adjust_status = float('{:.3f}'.format(adjust_status))
                                    logger.debug('Power Added: ' + str(adjust_status))
                                    if abs(adjust_status) < 0.2:
                                        power_counts = power_counts + 1
                                    # logger.debug(power_counts)
                                    if power_counts > 5:
                                        logger.info(
                                            Fore.RED + 'Power added was too small, Power adjust stop' + Style.RESET_ALL)
                                        continue
                                    else:
                                        if delta_power > 0:
                                            tag = 128
                                        elif delta_power <= 0:
                                            tag =192
                                        logger.debug('Tag:' + str(tag))
                                        gain = abs(round(delta_power)) + tag
                                        gain = hex(gain)
                                        gain = re.sub('0x', '', gain)
                                        logger.debug(result_evm + result_symbol_clock_error + result_lo_leakage + result_mask)
                                        logger.info('*************************************************************')
                    if AUTO_ADJUST_POWER == '2':
                        dt.tx(channel, mode, rates, bw, chain)
                        dt.adjust_power_cvt(channel, chain, '-18')
                        # get RESULT
                        iq_wanted.vsa(mw_iq, mode, bw, rates, channel, targetpower)
                        iq_wanted.analysis(mode, rates)
                        avg_power, result_pwr = iq_wanted.get_power('1', targetpower, spec_pwr)
                        peak_power, result_pwr = iq_wanted.get_peak_power('1')
                        avg_evm, result_evm = iq_wanted.get_evm(mode, spec_evm, evm_margin)
                        symbol_clock_error, result_symbol_clock_error = iq_wanted.get_ppm(mode, spec_symbol_clock_error)
                        lo_leakage, result_lo_leakage = iq_wanted.get_lo_leakage(mode, spec_lo_leakage)
                        obw, spec_obw, result_obw = iq_wanted.get_obw(bw, spec_obw_20M, spec_obw_40M, spec_obw_80M, spec_obw_160M)
                        mask, result_mask = iq_wanted.get_mask(spec_mask)
                        flatness, spec_flatness, result_flatness = iq_wanted.get_flatness(mode)
                        ramp_on_time, result_ramp_on_time, ramp_off_time, result_ramp_off_time = iq_wanted.get_ramp_time(mode)
                        if mode == '11b':
                            spec_ramp_on_time = spec_ramp_off_time = 2.0
                        else:
                            spec_ramp_on_time = spec_ramp_off_time = 'NA'
                        if result_pwr == result_evm == result_lo_leakage == result_mask == 'Pass':
                            finnal_result = 'Pass'
                        else:
                            finnal_result = 'Fail'
                    with open('./Result/' + tx_result_name, 'a+', newline='') as write_tx_result:
                        writer_file = csv.writer(write_tx_result)
                        writer_file.writerow([channel, rate, chain, targetpower, avg_power, peak_power, spec_pwr, result_pwr,
                                            avg_evm, spec_evm, result_evm, symbol_clock_error, spec_symbol_clock_error,
                                            result_symbol_clock_error, lo_leakage, spec_lo_leakage, result_lo_leakage, obw,
                                            spec_obw, result_obw, mask, spec_mask, result_mask, flatness, spec_flatness,
                                            result_flatness, ramp_on_time, spec_ramp_on_time, result_ramp_on_time,
                                            ramp_off_time, spec_ramp_off_time, result_ramp_off_time])
                    
                    new_row = pd.DataFrame([[channel,rate,chain,targetpower,avg_power,spec_pwr,avg_evm,spec_evm,symbol_clock_error,spec_symbol_clock_error,lo_leakage,spec_lo_leakage,mask,spec_mask,finnal_result]],columns=['Freqency','Rate','Chain','Target_Power','Measure_Power','Power_Accuracy','EVM','EVM_limit','Symbol_Error_Clock','PPM_limit','LO_Leakage','LO_limit','Mask','Mask_limit','Result'])
                    st.session_state.data = pd.concat([st.session_state.data,new_row], ignore_index = True)
                    placeholder.dataframe(st.session_state.data, use_container_width=True)
                    dt.tx_off(channel)
                    # iq_wanted.reset()
                elif item == 'RX':
                    if gen_rx_report == 1:
                        # GEN REPORT
                        rx_result_name = sn + '_' + 'RX_Result' + '_' + now_time + '.csv'
                        with open('./Result/' + rx_result_name, 'w', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow(
                                ['FREQ', 'DATA_RATE', 'CHAIN', 'SENSITIVITY SPEC', 'SENSITIVITY', 'RX PACKETS', 'PER', 'RESULT'])
                        if RX_DYNAMIC == '1':
                            rx_dynamic_result = sn + '_' + 'RX_Dynamic' + '_' + now_time + '.csv'
                            with open('./Result/' + rx_dynamic_result, 'w', newline='') as f:
                                writer = csv.writer(f)
                                writer.writerow(
                                    ['FREQ', 'DATA_RATE', 'CHAIN', 'VSG_POWER', 'VSG_Packets', 'PER', 'RESULT'])
                        gen_rx_report += 1
                    start = int(line[4])
                    stop = int(line[5])
                    per_list = []
                    sens_list = []
                    logger.info('Start: ' + str(start) + ' Stop: ' + str(stop))
                    # loss = iq.read_pathloss(channel, chain)
                    # dt.set_default()
                    # rx_counts = []
                    # dt.get_statistics()# init counts
                    # dt.rx()
                    dt.get_statistics()
                    # rx_counts.append(counts)
                    # dt.rx_on()
                    dt.rx(channel, mode, rates, bw, chain)
                    # logger.debug(channel)
                    iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                    per = dt.get_statistics()
                    # rx_counts.append(counts)
                    # per = 1.0 - (float(rx_counts[-1])) / float(RX_PACKETS)
                    per = float(per)
                    per = '{:.3f}'.format(per)
                    logger.debug(per)
                    if RX_DYNAMIC == '1':
                        if float(per) <= float(per_spec):
                            per_result = 'Pass'
                        else:
                            per_result = 'Fail'
                        with open('./Result/' + rx_dynamic_result, 'a+', newline='') as f2:
                            writer2 = csv.writer(f2)
                            writer2.writerow(
                                [channel, rate, chain, start, RX_PACKETS, per, per_result])
                    per_list.append(per)
                    sens_list.append(start)
                    if start > stop:
                        while start > stop and float(per) <= float(per_spec):
                            start = start - 1
                            # dt.rx(mode, channel, bw, rates, chain)
                            dt.rx(channel,mode, rates, bw, chain)
                            iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                            time.sleep(0.2)
                            per = dt.get_statistics()
                            # rx_counts.append(counts)
                            # per = 1.0 - (float(rx_counts[-1])) / float(RX_PACKETS)
                            per = float(per)
                            per = '{:.3f}'.format(per)
                            logger.debug(per)
                            per_list.append(per)
                            sens_list.append(start)
                            if RX_DYNAMIC == '1':
                                if float(per) <= float(per_spec):
                                    per_result = 'Pass'
                                else:
                                    per_result = 'Fail'
                                with open('./Result/' + rx_dynamic_result, 'a+', newline='') as f2:
                                    writer2 = csv.writer(f2)
                                    writer2.writerow(
                                        [channel, rate, chain, start, RX_PACKETS, per, per_result])
                        logger.debug(str(len(per_list)) + str(per_list))
                        logger.debug(str(len(sens_list)) + str(sens_list))
                        per = per_list[len(per_list) - 2]
                        sens = sens_list[len(sens_list) - 2]
                        logger.info('Sensitivity: ' + str(sens))
                        rate_t = re.sub('-', '_', rate)
                        rate_t = re.sub('\.', '_', rate_t)
                        sens_spec = eval('target_sens_' + rate_t)
                        if sens <= sens_spec and float(per) <= float(per_spec):
                            result = 'Pass'
                        else:
                            result = 'Fail'
                        with open('./Result/' + rx_result_name, 'a+', newline='') as f2:
                            writer2 = csv.writer(f2)
                            writer2.writerow(
                                [channel, rate, chain, sens_spec, sens, RX_PACKETS, per, result])
                    else:
                        while start < stop and float(per) <= float(per_spec):
                            start = start + 1
                            # dt.rx(mode, channel, bw, rates, chain)
                            # dt.rx()
                            iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                            time.sleep(0.2)
                            per = dt.get_statistics()
                            # rx_counts.append(counts)
                            # per = 1.0 - (float(rx_counts[-1])) / float(RX_PACKETS)
                            per = float(per)
                            per = '{:.3f}'.format(per)
                            logger.debug(per)
                            per_list.append(per)
                            sens_list.append(start)
                            if RX_DYNAMIC == '1':
                                if float(per) <= float(per_spec):
                                    per_result = 'Pass'
                                else:
                                    per_result = 'Fail'
                                with open('./Result/' + rx_dynamic_result, 'a+', newline='') as f2:
                                    writer2 = csv.writer(f2)
                                    writer2.writerow(
                                        [channel, rate, chain, start, RX_PACKETS, per, per_result])
                        logger.debug(str(len(per_list)) + str(per_list))
                        logger.debug(str(len(sens_list)) + str(sens_list))
                        per = per_list[len(per_list) - 2]
                        sens = sens_list[len(sens_list) - 2]
                        logger.info('Rx Level: ' + str(sens))
                        rate_t = re.sub('-', '_', rate)
                        rate_t = re.sub('\.', '_', rate_t)
                        max_spec = eval('target_MAX_' + rate_t)
                        if sens >= max_spec and float(per) <= float(per_spec):
                            result = 'Pass'
                        else:
                            result = 'Fail'
                        with open('./Result/' + rx_result_name, 'a+', newline='') as f2:
                            writer2 = csv.writer(f2)
                            writer2.writerow(
                                [channel, rate, chain, sens_spec, sens, RX_PACKETS, per, result])
                    logger.info(
                        '*************************************************************')
                    dt.rx_off()
                # elif item == 'AJ':
                #     if gen_aj_report == 1:
                #         # GEN REPORT
                #         aj_result_name = sn + '_' + 'AJ_Result' + '_' + now_time + '.csv'
                #         with open('./Result/' + aj_result_name, 'w', newline='') as f:
                #             writer = csv.writer(f)
                #             writer.writerow(['FREQ', 'DATA_RATE', 'CHAIN', 'Adjacent Channel Rejection SPEC',
                #                             'Adjacent Channel Rejection',
                #                             'RESULT'])
                #         gen_aj_report += 1
                #     iq_interfere.vsg_off()
                #     # GET SENS
                #     start = int(line[4])
                #     sens_list = []
                #     per_list = []
                #     logger.info('Start: ' + str(start))
                #     dt.get_statistics()  # reset counts
                #     # dt.rx_on()
                #     dt.rx()
                #     # logger.debug(channel)
                #     iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                #     per = dt.get_statistics()
                #     per_list.append(per)
                #     sens_list.append(start)
                #     if float(per) > float(per_spec):
                #         logger.info('Sensitivity fail!')
                #     else:
                #         while float(per) <= float(per_spec):
                #             start = start - 1
                #             # dt.rx(mode, channel, bw, rates, chain)
                #             # dt.rx()
                #             iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                #             per = dt.get_statistics()
                #             per_list.append(per)
                #             sens_list.append(start)
                #         logger.debug(str(len(per_list)) + str(per_list))
                #         logger.debug(str(len(sens_list)) + str(sens_list))
                #         per = per_list[len(per_list) - 2]
                #         sens = sens_list[len(sens_list) - 2]
                #         logger.info('Sensitivity: ' + str(sens))
                #         # AJ TEST
                #         aj_list = []
                #         aj_per_list = []
                #         # AJ sens
                #         if mode == '11':
                #             aj_sens = sens + 6
                #         else:
                #             aj_sens = sens + 3
                #         # GET SENS SPEC
                #         rate_t = re.sub('-', '_', rate)
                #         rate_t = re.sub('\.', '_', rate_t)
                #         aj_spec = eval('target_aj_' + rate_t)
                #         logger.debug(aj_spec)
                #         aj_start = aj_sens + aj_spec
                #         logger.debug(aj_start)
                #         # AJ aj_vsg
                #         iq_interfere.vsg_aj(mw_iq_inter, mode,
                #                             bw, rates, channel, aj_start)
                #         iq_wanted.vsg(mw_iq, mode, bw, rates, channel, aj_sens)
                #         aj_per = dt.get_statistics()
                #         aj_per_list.append(per)
                #         aj_list.append(aj_start)
                #         if float(aj_per) > float(per_spec):
                #             aj = aj_start
                #             result = 'Fail'
                #             iq_interfere.vsg_off()
                #         else:
                #             while float(aj_per) <= float(per_spec) and aj_start < -10:
                #                 aj_start = aj_start + 1
                #                 # dt.rx(mode, channel, bw, rates, chain)
                #                 # dt.rx()
                #                 iq_interfere.vsg_aj(
                #                     mw_iq_inter, mode, bw, rates, channel, aj_start)
                #                 iq_wanted.vsg(mw_iq, mode, bw, rates,
                #                             channel, aj_sens)
                #                 aj_per = dt.get_statistics()
                #                 aj_per_list.append(aj_per)
                #                 aj_list.append(aj_start)
                #             iq_interfere.vsg_off()
                #             logger.debug(str(len(aj_per_list)) + str(aj_per_list))
                #             logger.debug(str(len(aj_list)) + str(aj_list))
                #             aj_per = aj_per_list[len(aj_per_list) - 2]
                #             aj = aj_list[len(aj_list) - 2] - aj_sens
                #             logger.info('Adjacent Channel Rejection: ' + str(aj))
                #             # RESULT
                #             if aj < aj_spec:
                #                 result = 'Fail'
                #             else:
                #                 result = 'Pass'
                #             with open('./Result/' + aj_result_name, 'a+', newline='') as f3:
                #                 writer3 = csv.writer(f3)
                #                 writer3.writerow(
                #                     [channel, rate, chain, aj_spec, aj, result])
                #     logger.info(
                #         '*************************************************************')
                #     dt.rx_off()
                # elif item == 'NAJ':
                #     if gen_naj_report == 1:
                #         # GEN REPORT
                #         naj_result_name = sn + '_' + 'NAJ_Result' + '_' + now_time + '.csv'
                #         with open('./Result/' + naj_result_name, 'w', newline='') as f:
                #             writer = csv.writer(f)
                #             writer.writerow(['FREQ', 'DATA_RATE', 'CHAIN', 'NonAdjacent Channel Rejection SPEC',
                #                             'NonAdjacent Channel Rejection',
                #                             'RESULT'])
                #         gen_naj_report += 1
                #     if 2400 < int(channel) < 2483.5 and bw == '40':
                #         logger.info(
                #             'Test Channel is not right! No adjacent channel!')
                #     elif mode == '11':
                #         logger.info('Test mode is nor right!')
                #     else:
                #         iq_interfere.vsg_off()
                #         # GET SENS
                #         start = int(line[4])
                #         sens_list = []
                #         per_list = []
                #         logger.info('Start: ' + str(start))
                #         dt.get_statistics()  # reset counts
                #         # dt.rx_on()
                #         dt.rx()
                #         # logger.debug(channel)
                #         iq_wanted.vsg(mw_iq, mode, bw, rates, channel, start)
                #         per = dt.get_statistics()
                #         per_list.append(per)
                #         sens_list.append(start)
                #         if float(per) > float(per_spec):
                #             logger.info('Sensitivity fail!')
                #         else:
                #             while float(per) <= float(per_spec):
                #                 start = start - 1
                #                 # dt.rx(mode, channel, bw, rates, chain)
                #                 # dt.rx()
                #                 iq_wanted.vsg(mw_iq, mode, bw,
                #                             rates, channel, start)
                #                 per = dt.get_statistics()
                #                 per_list.append(per)
                #                 sens_list.append(start)
                #             logger.debug(str(len(per_list)) + str(per_list))
                #             logger.debug(str(len(sens_list)) + str(sens_list))
                #             per = per_list[len(per_list) - 2]
                #             sens = sens_list[len(sens_list) - 2]
                #             logger.info('Sensitivity: ' + str(sens))
                #             # AJ TEST
                #             naj_list = []
                #             naj_per_list = []
                #             # AJ sens
                #             naj_sens = sens + 3
                #             # GET SENS SPEC
                #             rate_t = re.sub('-', '_', rate)
                #             rate_t = re.sub('\.', '_', rate_t)
                #             naj_spec = eval('target_naj_' + rate_t)
                #             logger.debug(naj_spec)
                #             naj_start = naj_sens + naj_spec
                #             logger.debug(naj_start)
                #             # AJ aj_vsg
                #             iq_interfere.vsg_naj(
                #                 mw_iq_inter, mode, bw, rates, channel, naj_start)
                #             iq_wanted.vsg(mw_iq, mode, bw, rates,
                #                         channel, naj_sens)
                #             naj_per = dt.get_statistics()
                #             naj_per_list.append(per)
                #             naj_list.append(naj_start)
                #             if float(naj_per) > float(per_spec):
                #                 naj = naj_start
                #                 result = 'Fail'
                #                 iq_interfere.vsg_off()
                #             else:
                #                 while float(naj_per) <= float(per_spec) and naj_start < -10:
                #                     naj_start = naj_start + 1
                #                     # dt.rx(mode, channel, bw, rates, chain)
                #                     # dt.rx()
                #                     iq_interfere.vsg_naj(
                #                         mw_iq_inter, mode, bw, rates, channel, naj_start)
                #                     iq_wanted.vsg(mw_iq, mode, bw,
                #                                 rates, channel, naj_sens)
                #                     naj_per = dt.get_statistics()
                #                     naj_per_list.append(naj_per)
                #                     naj_list.append(naj_start)
                #                 iq_interfere.vsg_off()
                #                 logger.debug(str(len(naj_per_list)) +
                #                             str(naj_per_list))
                #                 logger.debug(str(len(naj_list)) + str(naj_list))
                #                 naj_per = naj_per_list[len(naj_per_list) - 2]
                #                 naj = naj_list[len(naj_list) - 2] - naj_sens
                #                 logger.info(
                #                     'NonAdjacent Channel Rejection: ' + str(naj))
                #                 # RESULT
                #                 if naj < naj_spec:
                #                     result = 'Fail'
                #                 else:
                #                     result = 'Pass'
                #                 with open('./Result/' + naj_result_name, 'a+', newline='') as f3:
                #                     writer3 = csv.writer(f3)
                #                     writer3.writerow(
                #                         [channel, rate, chain, naj_spec, naj, result])
                #         logger.info(
                #             '*************************************************************')
                        # dt.rx_off()
        logger.info('************************TEST DONE****************************')
        if dt is not None:
            # dt.cali_save(channel)
            dt.close()
        if iq_wanted is not None:
            iq_wanted.close()
        # if iq_interfere is not None:
        #     iq_interfere.close()