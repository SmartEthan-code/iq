#!usr/bin/env python
# _*_ encoding: utf-8 _*_
'''
@File		:qpst.py
@Time		:2020/08/07 14:10:25
@Author		:Ethan Wu
@Versio		:1.0
'''

import os
import pythoncom
import win32com.client
logger = logging.getLogger()

def QPST():
    pythoncom.CoInitialize()
    WMI = win32com.client.GetObject('winmgmts:')
    processCodeCov = WMI.ExecQuery('select * from Win32_Process where name ="QPSTConfig.exe"')
    if len(processCodeCov) > 0:
        os.system('TASKKILL /F /IM QPSTConfig.exe')
    os.chdir(r'C:\\Program Files (x86)\\Qualcomm\\QPST\\bin')
    retval = os.getcwd()
    os.system('start QPSTConfig.exe')
    logger.info('start QPSTConfig')

if __name__ == "__main__":
    QPST()