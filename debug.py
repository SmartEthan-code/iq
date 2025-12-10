# import re

# result = 'goodPackets = 100'
# rx_counts = re.search('goodPackets = (\d+)', result)[0]
# # rx_counts = re.sub('goodPackets = ', '', rx_counts)
# print(rx_counts)

# rate_11b = [1, 2, 5.5, 11]
# rates = 1
# for value, rate in enumerate(rate_11b):
#     if rate == rates:
#         print(value)

# rate_11b = [1, 2 ,5.5, 11]
# rate_11ag = [6, 9 ,12, 18, 24, 36, 48, 54]
# rate = rate_11b + rate_11ag
# print(rate)

# cali_channel_list = {'1':'308','7':'30B','11':'30E'}

# for channel in cali_channel_list:
#     print(channel)
#     print(cali_channel_list[channel])

# import logging
# # import imp
# # imp.reload(logging)
# logging.basicConfig(level=logging.DEBUG)
# logger = logging.getLogger(__name__)
# logger.info('22')
# logger.debug('sss')
# import re
# dbv = 'ROOT:rai0      mac:[0x8303c770]:00b900ba'
# print(dbv)
# dbv = re.search(']:(\w+)', dbv)[0][-3:]
# # dbv='0d8'
# print(dbv)
# print(int('0d8',16))
# if int(dbv,16) > 2048:
#     v = int(dbv,16) - 4096
# else:
#     v = int(dbv,16)/32
# print(v)

# 斜率：=SLOPE(B1:B5,A1:A5)
# 截距：=INTERCEPT(B1:B5,A1:A5)

# import numpy as np
# from scipy.stats import linregress

# xx=['3.04','3.93','4.73','5.54','6.1']
# yy=['6.75','7.78125','8.8125','9.78125','10.84375']
# x = np.array(xx)
# ydata = np.array(yy)
# slope, intercept, r_value, p_value, std_err = linregress(x,ydata)
# print(linregress(x,ydata))
# print(linregress(x,ydata)[0])
# y=slope*x+intercept

# v = 1.6815
# v = round(v*64,0)/64
# print(v)

# intercpet_act = -1.40625
# if intercpet_act < 0:
#     intercpet_hex = hex(int(intercpet_act*32+4096))
# else:
#     intercpet_hex = hex(int(intercpet_act*32))
# print(intercpet_hex)

# slope_hex = '3C'
# intercpet_hex = 'C6F'
# print(bin(int(intercpet_hex,16)))
# tssi_offset = bin(int(intercpet_hex,16))
# tssi_offset_new = tssi_offset[:-4]
# print(tssi_offset_new)
# tssi_offset_s = tssi_offset[-4:-3]
# print(tssi_offset_s)
# print(bin(int(slope_hex,16)))
# if int(tssi_offset_s) == 1:
#     slope_new = int(slope_hex,16) + 128
# else:
#     slope_new = int(slope_hex,16)
# slope_new = hex(slope_new)
# print(slope_new)
# tssi_offset_new = hex(int(tssi_offset_new,2))
# print(tssi_offset_new)

# print(int(440,16))

# offset_addr_list = ['440','441','442','443','446','447',
# '448','449','44C','44D','44E','44F','452','453']
# for addr in offset_addr_list:
#     print(addr)
#     print(int(addr,16))
# rate = 54
# rate_11ag = [6,54]
# if int(rate) in rate_11ag:
#     print(rate)

# delta_pwr = 4
# adjust_pwr = abs(int(delta_pwr*2))
# if delta_pwr> 0 and delta_pwr <= 3.5:
#     tag = '0'
#     offset = str(bin(adjust_pwr))[2:]
# elif delta_pwr <0 and delta_pwr>=-3.5:
#     tag = '1'
#     offset = str(bin(adjust_pwr))[2:]
# elif delta_pwr > 3.5:
#     tag = '0'
#     offset = '111'
# elif delta_pwr <-3.5:
#     tag = '1'
#     offset = '111'
# ft_value = (tag + offset)*2
# print(ft_value)
# channel = [36, 52]
# c = 0
# cali_targetPwr3offset_addr = [['416','417','418'],['419','41A','41B'],['41C','41D','41E'],['41F','420','421'],
#                     ['428','429','42A'],['42B','42C','42D'], ['42E','42F','430'],['431','432','433'],['434','435','436'],['437','438','439'],
#                     ['43A','43B','43C'],['43D','43E','43F']]
# for ch in channel:
#     for addr in cali_targetPwr3offset_addr[c]:
#         print(ch,addr)
# c+1

# s = 16.5
# s = s*2
# t = hex(int(s))
# print(t)

# s = 4
# t =bin(s)
# print(t)
# mode  = '11b'
# rate = '2'
# rate_11b = [1.0, 2.0, 5.5, 11.0]

# if mode == '11b' and float(rate) in rate_11b:
#     for value, item in enumerate(rate_11b):
#         print(value,item)
#         if rate == item:
#             rates = value
#             modes = 0

# # rate = float(rate)
# if mode == '11b' and float(rate) in rate_11b:
#     modes = 0
#     rates = rate_11b.index(float(rate))
#     print(rates)
# import re
# init_ppm = '16'
# offset = bin(int(init_ppm))[-6:]
# print(offset)
# offset = re.findall('b(.+)', str(offset))[0]
# print(offset)
# off_l = len(offset)
# print(off_l)
# add_s = 5 - off_l
# print(add_s)
# s = '0'
# for i in range(add_s):
#     s += '0'
# print(s)
# ss = '11' + s + str(offset)
# print(ss) 
# offset_new = hex(int(ss,2))
# print(offset_new)

# import win32api,win32con

# win32api.MessageBox(0,"xxx",'222',win32con.MB_ICONASTERISK)

# # win32api.MessageBox(0, "这是一个测试消息", "消息框标题",win32con.MB_OK)
# for i in range(10):
#     print(i)


# import win32gui,win32con


# wdname1=u"焦点资讯"

# hwnd=win32gui.FindWindow(0,wdname1)
# print(hwnd)
# win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)

# from tkinter import messagebox

# def mess():
#     messagebox.showinfo('Test','TESTING')

# def info():
#     for i in range(10):
#         print(i)

# mess()
# info()

# import re

# s = '2'
# s = re.sub('\.','_',s)
# print(s)
# import serial
# # from pyserial import serialpip 

# sn = serial.Serial('COM11', 962100)
# sn.timeout = 1
# sn.write(b'ls')
# command_result = sn.readlines()
# for result in command_result:
#     print(result)

# import os
# import re
# result = os.popen('adb shell iwpriv ra0 set ATERXSTAT=0;dmesg -c')
# print(result)
# r = result.readlines()
# print(r)
# # import re

# # default_offset = [b'iwpriv ra0 e2p 77\r\n', b'[77992.366987] <==RTMPIoctlE2PROM\r\n', b'ra0       e2p:\r\n', b'[0x0077]:0x00B2  \r\n', b'root@OpenWrt:~# ']
# # # default_offset = re.sub('\s','',str(default_offset))
# # print(default_offset, type(default_offset))

# # default_offset = re.findall(':0x([a-zA-Z0-9]+)', str(r))[0][-2:]
# # print(default_offset)
# res = re.findall('all_mac_rx_ok_cnt : (\w+)', str(r))[0]
# print(res)
# import re

# tag = 8
# offset = 0

# ft_value = tag + offset
# ft_value = '{:04b}'.format(ft_value)
# print(ft_value)
# ft_value = ft_value*2
# print(ft_value)
# # ft_value = str(bin(ft_value))[2:]
# # ft_value = re.sub('0x','',ft_value)
# # ft_value = bin(ft_value)*2
# ft_value = hex(int(ft_value,2))
# ft_value = re.sub('0x','',ft_value)
# print(ft_value)


# import os
# import re
# # result = os.popen(f'adb shell md5sum /mnt/vendor/nvcfg/e2p')
# # # print(result)
# # r = result.readlines()
# # print(r)
# # result = re.findall('(\w+) ', str(r))[0]
# # print(result)



# result = os.popen(f'adb shell md5sum /mnt/vendor/nvcfg/e2p')
# # print(result)
# r = result.readlines()
# print(r)
# result = re.findall('(\w+) ', str(r))[0]
# print(result)
# path = os.getcwd()
# print(path)
# os.popen(f'echo {result} >{path}\e2p.md5')
# result = os.popen(f'adb push {path}\e2p.md5 /mnt/vendor/nvcfg\n')
# r = result.readlines()
# print(r)


# import pyvisa

# class IQxel:
#     def __init__(self, ip, visaDLL=None, *args):
#         self.ip = ip
#         # self.visaDLL = 'C:\windows\system32\visa64.dll' if visaDLL is None else visaDLL
#         self.address = 'TCPIP0::%s::hislip0::INSTR' % self.ip
#         # self.resourceManager = visa.ResourceManager(self.visaDLL)
#         self.resourceManager = pyvisa.ResourceManager()
#         self.instance = self.resourceManager.open_resource(self.address)

#     def close(self):
#         if self.instance is not None:
#             self.resourceManager.close()
#             self.instance = None
#         else:
#             exit(1)

#     def reset(self):
#         self.instance.write('*RST')
#         self.instance.write('CLE:ALL')

#     @property
#     def read_idn(self):
#         idn = self.instance.query('*IDN?')
#         print(idn)



# if __name__ == '__main__':
#     iq = IQxel('192.168.100.254')
#     iq.read_idn
#     iq.reset

# import re

# default_offset = '[0x0077]:0x00AA'
# print(default_offset)
# print(type(default_offset))
# default_offset = re.findall(':0x([a-zA-Z0-9]+)', str(default_offset))[0][-2:]
# print(default_offset)
# default_offset = bin(int(default_offset, 16))[-7:]
# print(default_offset)
# default_offset = int(default_offset,2)
# print(default_offset)





from parameters import IQ_IP, IQ_PORT, IQ_ROUT, EVM_AG, EVM_N, EVM_AC, EVM_AX, RL, \
        IQ_IP_INTERFERE, IQ_PORT_INTERFERE, IQ_ROUT_INTERFERE, PATHLOSS_WANGTED, \
        PATHLOSS_INTERFERE, DUT_IP, DUT_SSH_PORT, DUT_USERNAME, DUT_PASSWORD, \
        DUT_COM, DUT_BAUDRATE, EXT1, EXT2, EXT3, ID_2G, ID_5G_LOW, ID_5G_HIGH, ID_6G_LOW, ID_6G_HIGH, PHYID_2G, \
        PHYID_5G_LOW, PHYID_5G_HIGH, PHYID_6G_LOW, PHYID_6G_HIGH, LOG_ENABLE, CALI_2G, CALI_5G, CALI_6G, AUTO_ADJUST_POWER, \
        accuracy_limit_left, accuracy_limit_right, RX_PACKETS, RX_DYNAMIC, CALI_2G_POWER, \
        CALI_5G_POWER, CALI_6G_POWER, CALI_TSSI
import pyvisa
import time
import csv
from colorama import init, Fore, Style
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


# class IQxel:
#     def __init__(self, ip, visaDLL=None, *args):
#         self.ip = ip
#         # self.visaDLL = 'C:\windows\system32\visa64.dll' if visaDLL is None else visaDLL
#         self.address = 'TCPIP0::%s::hislip0::INSTR' % self.ip
#         # self.resourceManager = visa.ResourceManager(self.visaDLL)
#         self.resourceManager = pyvisa.ResourceManager()
#         self.instance = self.resourceManager.open_resource(self.address)

#     def close(self):
#         if self.instance is not None:
#             self.resourceManager.close()
#             self.instance = None
#         else:
#             exit(1)

#     def __formats__(self, format_spec: object) -> object:
#         """
#         format the result
#         :param format_spec:
#         :return:
#         """
#         self.format_spec = format_spec
#         format_spec = float(format_spec)
#         format_spec = '{:.3f}'.format(format_spec)
#         return format_spec

#     def save_image(self, imagname, fmt):
#         """
#         if save image
#         :param imagname:
#         :param fmt:
#         :return:
#         """
#         assert fmt in ['jpg', 'png'], 'Invalid postfix of image'
#         logger.debug('MMEM:STOR:IMAG "%s.%s"' % (imagname, fmt))
#         self.instance.write('MMEM:STOR:IMAG "%s.%s"' % (imagname, fmt))

#     def reset(self):
#         self.instance.write('*RST')
#         self.instance.write('CLE:ALL')

#     @property
#     def read_idn(self):
#         idn = self.instance.query('*IDN?')
#         logger.debug(idn)
#         iq_model = idn.split(',')[1]
#         logger.debug(iq_model)
#         iq_model = iq_model[1]
#         logger.debug(iq_model)
#         IQ_PORT_model = IQ_PORT.isdigit()
#         logger.debug(IQ_PORT_model)
#         if iq_model == 'IQXEL' and IQ_PORT_model is True:
#             mw = ''
#         elif iq_model == 'IQXEL-M' and IQ_PORT_model is False:
#             mw = ''
#         elif iq_model == 'IQXEL-MW' and IQ_PORT_model is False:
#             mw = 'M'
#         elif iq_model == 'IQXEL-M2W' and IQ_PORT_model is False:
#             mw = ''
#         else:
#             mw = ''
#         logger.debug(mw)
#         return mw

#     def set_pathloss(self, pathloss):
#         """
#         set pathloss, needs to change to support to 8x8 or any path
#         2019-11-15 support for any path
#         :return:
#         """
#         pathloss_list = []
#         with open(pathloss) as f:
#             pathloss = csv.reader(f)
#             for path_loss in pathloss:
#                 logger.debug(path_loss)
#                 pathloss_list.append(path_loss)
#             # write pathloss to iq
#             rows = [row for row in pathloss_list]
#             path_num = len(rows[0]) - 1
#             for path in range(path_num):
#                 logger.debug(path)
#                 self.instance.write(
#                     'MEM:TABLE "' + str(path) + '"; MEM:TABLE:DEFINE "FREQ,LOSS"')
#                 for path_loss in pathloss_list:
#                     channel = path_loss[0]
#                     pathloss = path_loss[path + 1]
#                     logger.debug(pathloss)
#                     self.instance.write('MEM:TABLE "' + str(path) + '";MEMory:TABLe:INSert:POINt %s MHz,%s' %
#                                         (channel, pathloss))
#                 self.instance.write('MEMory:TABLe "' +
#                                     str(path) + '";MEMory:TABLe:STORe')

#     def use_pathloss(self, mw, chain):
#         self.instance.write('%sVSA%s;RFC:USE "%s",RF%s' %
#                             (mw, IQ_ROUT, chain, IQ_PORT))
#         self.instance.write('%sVSA%s;RFC:STAT  ON,RF%s' %
#                             (mw, IQ_ROUT, IQ_PORT))
#         self.instance.write('%sVSG%s;RFC:USE "%s",RF%s' %
#                             (mw, IQ_ROUT, chain, IQ_PORT))
#         self.instance.write('%sVSG%s;RFC:STAT  ON,RF%s' %
#                             (mw, IQ_ROUT, IQ_PORT))

#     def vsa(self, mw, mode, bw, rates, channel, target_power):
#         # print(mw, IQ_ROUT, IQ_PORT, IQ_ROUT)
#         self.instance.write('%sROUT%s;PORT:RES RF%s,VSA%s' %
#                             (mw, IQ_ROUT, IQ_PORT, IQ_ROUT))
#         self.instance.write('CHAN1;WIFI')
#         self.instance.write('VSA1;TRIG:SOUR VIDeo')
#         logger.debug(channel)
#         channels = int(channel) * 1000000
#         logger.debug(channels)
#         self.instance.write('%sVSA%s;FREQ:cent %s' %
#                             (mw, IQ_ROUT, str(channels)))
#         if RL == '1':
#             self.instance.query_ascii_values(
#                 '%sVSA%s;RLEVel:AUTO;*wai;*opc?' % (mw, IQ_ROUT))
#         else:
#             rlevel = int(target_power) + 10
#             logger.debug(str(rlevel))
#             self.instance.query_ascii_values(
#                 '%sVSA%s;RLEV %d;*wai;*opc?' % (mw, IQ_ROUT, rlevel))
#         if int(bw) > 80:
#             sampling_rate = 240000000
#         else:
#             sampling_rate = 160000000
#         self.instance.write('%sVSA%s;SRAT %d' % (mw, IQ_ROUT, sampling_rate))
#         if mode == '11b':
#             capture_time = (32 - float(rates) * 2) / 1000
#             standard = 'DSSS'
#             mask_limit = 'AUTO'
#         elif mode == '11g' or mode == '11a':
#             capture_time = (13.2 - float(rates) * 3 / 16) / 1000
#             # capture_time = 0.009
#             standard = 'OFDM'
#             mask_limit = 'AUTO'
#         elif mode == '11n':
#             capture_time = (12.5 - float(rates) / 2) / 1000
#             # capture_time = 0.009
#             standard = 'OFDM'
#             mask_limit = 'AUTO'
#         elif mode == '11ac':
#             # capture_time = (8 - float(rates) * 2 / 3) / 1000
#             capture_time = 0.005
#             standard = 'OFDM'
#             mask_limit = 'AUTO'
#         elif mode == '11ax':
#             # capture_time = (9 - float(rates) * 2 / 3) / 1000
#             capture_time = 0.0025
#             standard = 'OFDM'
#             mask_limit = '11AX'
#         elif mode == '11be':
#             # capture_time = (9 - float(rates) * 2 / 3) / 1000
#             capture_time = 0.0025
#             standard = 'OFDM'
#             mask_limit = '11BE'
#         else:
#             capture_time = 0.01
#             standard = 'OFDM'
#             mask_limit = 'AUTO'
#         if mode == '11a' and EVM_AG == '1':
#             channel_estimation = 'DATA'
#         elif mode == '11g' and EVM_AG == '1':
#             channel_estimation = 'DATA'
#         elif mode == '11n' and EVM_N == '1':
#             channel_estimation = 'DATA'
#         elif mode == '11ac' and EVM_AC == '1':
#             channel_estimation = 'DATA'
#         elif mode == '11ax' and EVM_AX == '1':
#             channel_estimation = 'DATA'
#         elif mode == '11be' and EVM_AX == '1':
#             channel_estimation = 'DATA'
#         else:
#             channel_estimation = 'LTF'
#         capture_time = self.__formats__(capture_time)
#         logger.debug('Captime: ' + str(capture_time))
#         self.instance.write('CHAN1;WIFI;CONF:STAN %s' % standard)
#         self.instance.write('CHAN1;WIFI;CONF:OFDM:CEST %s' %
#                             channel_estimation)
#         self.instance.write('CHAN1;WIFI;CONF:SPEC:HLIM:TYPE %s' % mask_limit)
#         self.instance.write('VSA%s;CAPT:TIME %s' % (IQ_ROUT, capture_time))


# try:
#     iq_wanted = IQxel(IQ_IP)
# except Exception as err:
#     logger.info(err)
#     iq_wanted = None
#     logger.info(Fore.RED + 'IQ connect fail!' + Style.RESET_ALL)
#     exit(1)
# else:
#     mw_iq = iq_wanted.read_idn
#     iq_wanted.set_pathloss(PATHLOSS_WANGTED)
#     iq_wanted.use_pathloss(mw_iq,'2')
#     logger.info('IQ connected!')
import re

# default_offset = 'sdfds:0x42'
# logger.debug(default_offset)
# default_offset = re.findall(':0x(.+)', default_offset)[0].strip()[-2:]
# logger.debug(default_offset)
# default_offset = bin(int(default_offset, 16))[-7:]
# logger.debug(default_offset)
# default_offset = int(default_offset,2)
# logger.debug(default_offset)
# default_offset = 66
# new_ppm_setting = 98
# delta = new_ppm_setting - default_offset
# logger.debug(delta)
# if int(delta) >= 0:
#     contr_bit = '1'
# else:
#     contr_bit = '0'
# offset = bin(abs(int(delta)))[-6:]
# logger.debug(offset)
# try:
#     offset = re.findall('b(.+)', str(offset))[0]
# except Exception as err:
#     logger.error(err)
# else:
#     offset = offset
# logger.debug(offset)
# off_l = len(offset)
# logger.debug(off_l)
# add_s = 6 - off_l
# s = ''
# for i in range(add_s):
#     s += '0'
# offset_new = '1' + contr_bit + s + str(offset)
# logger.debug(offset_new)
# offset_new = hex(int(offset_new,2))
# logger.debug(offset_new)
# offset_new = re.sub('0x','',offset_new)
# logger.debug(offset_new)

# delta_ppm = 32
# contr_bit = 192


# offset_new = contr_bit + delta_ppm
# offset_new = hex(offset_new)
# print(offset_new)

# delta_pwr = 0.5
# adjust_pwr = abs(int(delta_pwr*2))

# if delta_pwr> 0 and delta_pwr <= 3.5:
#     tag = 8
#     offset = adjust_pwr
#     print(offset)
# elif delta_pwr <0 and delta_pwr>=-3.5:
#     tag = 0
#     offset = adjust_pwr
#     print(offset)
# elif delta_pwr > 3.5:
#     tag = 8
#     offset = 7
# elif delta_pwr <-3.5:
#     tag = 0
#     offset = 7
# print(tag,offset)
# ft_value = str(tag + offset)
# print(ft_value)
# ft_value = hex(int(ft_value))
# ft_value = re.sub('0x','',ft_value)
# print(ft_value)
# ft_value = ft_value*2
# print(ft_value)

import re
str='hello123'
r=re.match('h\d+',str)
print(r.group())